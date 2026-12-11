"""API FastAPI d'AgriScan.

Lancement :   uvicorn backend.main:app --reload
Documentation interactive (Swagger) :   http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from . import database, gemini, seed

app = FastAPI(title="AgriScan API")
database.init_db()  # crée la base SQLite au démarrage
seed.add_sample_data()  # + 4 analyses d'exemple si la table est vide


# ───────────────────────────── modèles de données ─────────────────────────────
class RegisterIn(BaseModel):
    full_name: str
    email: str
    password: str


class LoginIn(BaseModel):
    email: str
    password: str


class SaveAnalysisIn(BaseModel):
    user_id: int
    result: dict  # diagnostic renvoyé par /analyze
    image: str  # photo (data URI)


# ───────────────────────────── routes ─────────────────────────────
@app.get("/health")
def health():
    """Le backend répond-il ? Gemini est-il configuré ?"""
    return {"status": "ok", "gemini": gemini.is_configured()}


@app.post("/register")
def register(body: RegisterIn):
    user = database.create_user(body.full_name, body.email, body.password)
    if user is None:
        raise HTTPException(409, "Un compte existe déjà avec cet e-mail.")
    return user


@app.post("/login")
def login(body: LoginIn):
    user = database.check_login(body.email, body.password)
    if user is None:
        raise HTTPException(401, "E-mail ou mot de passe incorrect.")
    return user


@app.post("/analyze")
def analyze(image: UploadFile = File(...)):
    """Envoie la photo à Gemini et renvoie le diagnostic (sans l'enregistrer)."""
    try:
        result = gemini.analyze_image(image.file.read(), image.content_type or "image/jpeg")
    except gemini.GeminiError as err:
        raise HTTPException(502, str(err))
    if not result.get("is_tomato"):
        raise HTTPException(422, "Aucune tomate n'a été reconnue sur cette photo. Cadrez une feuille, une tige ou un fruit de tomate.")
    return result


@app.post("/analyses")
def save_analysis(body: SaveAnalysisIn):
    """Enregistre une analyse dans la base de données."""
    return {"id": database.save_analysis(body.user_id, body.result, body.image)}


@app.get("/analyses")
def list_analyses(user_id: int):
    """Historique des analyses d'un utilisateur."""
    return database.list_analyses(user_id)


@app.get("/database")
def show_database():
    """(Démo) Contenu des tables, affiché dans la barre latérale de l'application."""
    return database.preview_tables()
