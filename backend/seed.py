"""Jeu de données d'exemple : 4 analyses pour le compte de démo.

Elles sont ajoutées une seule fois, quand la table `analyses` est vide, pour que l'historique,
les chiffres de l'accueil et la table affichée pendant la démo ne soient jamais vides.
"""
import base64
import io
from pathlib import Path

from PIL import Image

from . import database

IMAGES_DIR = Path(__file__).parent.parent / "static" / "images"

# Deux diagnostics types, dans le même format que la réponse de Gemini
SEPTORIOSE = {
    "is_tomato": True, "plant_part": "feuille", "status": "disease",
    "disease_name": "Septoriose", "latin_name": "Septoria lycopersici", "disease_type": "Maladie fongique",
    "severity": "Modérée",
    "summary": "Votre cas présente une anomalie ou une maladie : de petites taches rondes à centre clair couvrent la feuille.",
    "about": "La septoriose est une maladie fongique qui provoque de petites taches sur les feuilles et peut dégarnir le plant.",
    "symptoms": [
        {"label": "Petites taches brunes ou grises", "tone": "orange"},
        {"label": "Jaunissement des feuilles", "tone": "yellow"},
        {"label": "Dessèchement progressif", "tone": "red"},
    ],
    "factors": ["Humidité élevée", "Mauvaise circulation de l'air", "Feuillage régulièrement mouillé"],
    "recommendations": [
        {"title": "Retirez les feuilles atteintes", "text": "Coupez les feuilles tachées et jetez-les hors de la parcelle."},
        {"title": "Arrosez au pied", "text": "Évitez de mouiller le feuillage, surtout en fin de journée."},
        {"title": "Aérez les plants", "text": "Espacez les pieds et taillez les gourmands pour mieux ventiler."},
        {"title": "Faites confirmer le diagnostic", "text": "En cas d'aggravation, demandez conseil à un technicien agricole."},
    ],
}
SAIN = {
    "is_tomato": True, "status": "healthy", "severity": "Aucune",
    "summary": "Votre cas ne présente aucune anomalie visible : le feuillage est vert et vigoureux.",
    "about": "Aucun signe de maladie n'a été détecté. Un suivi régulier permet de repérer tôt les premiers symptômes.",
    "symptoms": [], "factors": [],
    "recommendations": [
        {"title": "Arrosage régulier", "text": "Arrosez au pied, tôt le matin."},
        {"title": "Surveillance", "text": "Scannez à nouveau vos tomates chaque semaine."},
    ],
}

# (photo, diagnostic, indice de confiance, ancienneté) : de la plus ancienne à la plus récente
SAMPLES = [
    ("leaf_yellow", SEPTORIOSE, 88, "-7 days"),
    ("leaf_hand", SEPTORIOSE, 91, "-3 days"),
    ("tomato_field", SAIN, 97, "-1 day"),
    ("leaf_scan", SEPTORIOSE, 94, "-2 hours"),
]


def _thumbnail(name: str) -> str:
    """Photo d'exemple réduite (≈ 30 Ko) sous forme de data URI."""
    with Image.open(IMAGES_DIR / f"{name}.jpg") as img:
        img.thumbnail((480, 480))
        buffer = io.BytesIO()
        img.convert("RGB").save(buffer, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def add_sample_data() -> None:
    """Ajoute les analyses d'exemple si la table est vide."""
    with database.connect() as db:
        is_empty = db.execute("SELECT COUNT(*) FROM analyses").fetchone()[0] == 0
        demo_user = db.execute("SELECT id FROM users WHERE email = ?", (database.DEMO_EMAIL,)).fetchone()
    if is_empty and demo_user:
        for photo, diagnosis, confidence, age in SAMPLES:
            database.save_analysis(demo_user["id"], {**diagnosis, "confidence": confidence}, _thumbnail(photo), age)
