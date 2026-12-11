"""Base de données SQLite : 2 tables (users, analyses) et les requêtes SQL associées.

Le fichier `backend/agriscan.db` est créé automatiquement au premier lancement.
On peut l'ouvrir avec n'importe quel outil SQLite (ex. extension « SQLite Viewer » de VS Code).
"""
import hashlib
import json
import secrets
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "agriscan.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,              -- jamais le mot de passe en clair
    created_at    TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS analyses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    plant       TEXT NOT NULL,                -- toujours « Tomate » (l'app ne traite que la tomate)
    disease     TEXT NOT NULL,                -- ex. « Septoriose »
    status      TEXT NOT NULL,                -- 'disease' ou 'healthy'
    confidence  INTEGER NOT NULL,             -- 0 à 100
    result_json TEXT NOT NULL,                -- réponse complète de Gemini
    image       TEXT NOT NULL,                -- photo (data URI JPEG)
    created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

# Compte de démonstration (pré-rempli sur l'écran de connexion)
DEMO_EMAIL = "mohamed.benali@gmail.com"
DEMO_PASSWORD = "Agri#2026Scan"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # accès aux colonnes par leur nom
    return conn


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(8)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${digest}"


def check_password(password: str, stored: str) -> bool:
    salt = stored.split("$")[0]
    return secrets.compare_digest(hash_password(password, salt), stored)


def init_db() -> None:
    """Crée les tables et le compte de démonstration s'ils n'existent pas."""
    with connect() as db:
        db.executescript(SCHEMA)
    create_user("Mohamed Benali", DEMO_EMAIL, DEMO_PASSWORD)  # ignoré s'il existe déjà


# ───────────────────────────── utilisateurs ─────────────────────────────
def create_user(full_name: str, email: str, password: str) -> dict | None:
    """Insère un utilisateur. Retourne None si l'e-mail existe déjà."""
    try:
        with connect() as db:
            cur = db.execute(
                "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                (full_name, email.lower(), hash_password(password)),
            )
            return {"id": cur.lastrowid, "full_name": full_name, "email": email.lower()}
    except sqlite3.IntegrityError:  # contrainte UNIQUE sur l'e-mail
        return None


def check_login(email: str, password: str) -> dict | None:
    """Retourne l'utilisateur si e-mail + mot de passe sont corrects, sinon None."""
    with connect() as db:
        row = db.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    if row and check_password(password, row["password_hash"]):
        return {"id": row["id"], "full_name": row["full_name"], "email": row["email"]}
    return None


# ───────────────────────────── analyses ─────────────────────────────
def save_analysis(user_id: int, result: dict, image: str, age: str = "+0 seconds") -> int:
    """Enregistre une analyse (le résultat Gemini est stocké en JSON). `age` sert au jeu d'exemple."""
    status = result.get("status", "disease")
    disease = "Plant en bonne santé" if status == "healthy" else result.get("disease_name", "Anomalie détectée")
    with connect() as db:
        cur = db.execute(
            "INSERT INTO analyses (user_id, plant, disease, status, confidence, result_json, image, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now', ?))",
            (user_id, "Tomate", disease, status,
             result.get("confidence", 0), json.dumps(result, ensure_ascii=False), image, age),
        )
        return cur.lastrowid


def list_analyses(user_id: int) -> list[dict]:
    """Analyses d'un utilisateur, de la plus récente à la plus ancienne."""
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM analyses WHERE user_id = ? ORDER BY id DESC LIMIT 30", (user_id,)
        ).fetchall()
    return [{**dict(r), "result": json.loads(r["result_json"])} for r in rows]


def preview_tables() -> dict:
    """Contenu des tables pour l'affichage de démonstration (sans mot de passe ni image)."""
    with connect() as db:
        users = db.execute("SELECT id, full_name, email, created_at FROM users").fetchall()
        analyses = db.execute(
            "SELECT id, user_id, plant, disease, status, confidence, created_at FROM analyses ORDER BY id DESC"
        ).fetchall()
    return {"users": [dict(r) for r in users], "analyses": [dict(r) for r in analyses]}
