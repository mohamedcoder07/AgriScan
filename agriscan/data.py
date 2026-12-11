"""Données fictives cohérentes avec la maquette (aucun appel réseau).

Les analyses, elles, viennent de la base de données (voir backend/). Les diagnostics de ce fichier
ne servent que de secours quand on ouvre un écran de résultat sans avoir fait d'analyse.
"""
from __future__ import annotations

from dataclasses import dataclass, field

USER = {
    "first_name": "Mohamed",
    "full_name": "Mohamed Benali",
    "email": "mohamed.benali@gmail.com",
    "phone": "6 12 34 56 78",
    "dial_code": "+212",
    "avatar": "avatar",
}

# Compte de démonstration créé par le backend (voir backend/database.py)
DEMO_PASSWORD = "Agri#2026Scan"

WEATHER = {"temp": "24°", "label": "Ensoleillé", "humidity": "78 %"}

DAILY_TIP = "Surveillez régulièrement l'apparition de taches sur les feuilles de vos tomates."


@dataclass(frozen=True)
class Analysis:
    """Une ligne de l'historique (lue dans la table `analyses` de la base de données)."""
    id: str
    plant: str
    emoji: str
    image_url: str  # photo enregistrée (data URI)
    when: str
    status: str  # "disease" | "healthy"
    summary: str  # maladie, ou « Plant en bonne santé »
    badge: str
    confidence: int
    diagnosis: "Diagnosis"  # diagnostic complet


@dataclass(frozen=True)
class Symptom:
    icon: str
    label: str
    tone: str  # "orange" | "yellow" | "red"


@dataclass(frozen=True)
class Factor:
    icon: str
    label: str


@dataclass(frozen=True)
class Diagnosis:
    key: str
    name: str
    latin: str
    kind: str  # « Maladie fongique »
    plant: str
    plant_emoji: str
    status: str  # "disease" | "healthy"
    confidence: int
    severity: str  # Faible | Modérée | Élevée | Aucune
    severity_level: int  # 0..3 (segments de la jauge)
    summary: str
    about: str
    hero_image: str
    affected: list[str]
    symptoms: list[Symptom]
    factors: list[Factor]
    recommendations: list[tuple[str, str, str]] = field(default_factory=list)  # (icône, titre, texte)
    hero_url: str | None = None  # photo de l'utilisateur (prioritaire sur hero_image)


DIAGNOSES: dict[str, Diagnosis] = {
    "septoriose": Diagnosis(
        key="septoriose",
        name="Septoriose",
        latin="Septoria lycopersici",
        kind="Maladie fongique",
        plant="Feuille de tomate",
        plant_emoji="🍃",
        status="disease",
        confidence=94,
        severity="Modérée",
        severity_level=2,
        summary=("Votre plant de tomate présente des signes compatibles avec la septoriose, "
                 "une maladie fongique qui affecte principalement les feuilles."),
        about=("La septoriose est une maladie qui provoque l'apparition de petites "
               "taches sur les feuilles de tomate."),
        hero_image="septoria_closeup",
        affected=["leaf_hand", "leaf_yellow", "leaf_scan"],
        symptoms=[
            Symptom("ring", "Petites taches brunes ou grises", "orange"),
            Symptom("leaf", "Jaunissement des feuilles", "yellow"),
            Symptom("sun", "Dessèchement progressif", "red"),
        ],
        factors=[
            Factor("droplet", "Humidité élevée"),
            Factor("wind", "Mauvaise circulation de l'air"),
            Factor("rain", "Feuillage régulièrement mouillé"),
        ],
        recommendations=[
            ("scissors", "Retirez les feuilles atteintes",
             "Coupez les feuilles tachées et jetez-les hors de la parcelle."),
            ("droplet", "Arrosez au pied",
             "Évitez de mouiller le feuillage, surtout en fin de journée."),
            ("wind", "Aérez les plants",
             "Espacez les pieds et taillez les gourmands pour mieux ventiler."),
            ("shield", "Traitement adapté",
             "En cas d'aggravation, demandez conseil à un technicien agricole."),
        ],
    ),
    "healthy": Diagnosis(
        key="healthy",
        name="Plant en bonne santé",
        latin="Aucune anomalie détectée",
        kind="Plant sain",
        plant="Plant de tomate",
        plant_emoji="🍅",
        status="healthy",
        confidence=97,
        severity="Aucune",
        severity_level=0,
        summary="Aucun signe de maladie n'a été détecté sur vos tomates. Continuez la surveillance régulière.",
        about="Vos tomates semblent en bonne santé. Un suivi régulier permet de repérer tôt les premiers symptômes.",
        hero_image="tomato_field",
        affected=[],
        symptoms=[],
        factors=[],
        recommendations=[
            ("droplet", "Arrosage régulier", "Arrosez au pied, tôt le matin."),
            ("scan", "Surveillance", "Scannez à nouveau vos tomates chaque semaine."),
        ],
    ),
}

GALLERY_PHOTOS: list[str] = [
    "leaf_scan", "leaf_hand", "leaf_yellow",
    "septoria_closeup", "hand_leaf", "tomato_field",
]
GALLERY_TABS = ["Récentes", "Tomates", "Favoris"]
GALLERY_FILTERS = {
    "Récentes": list(range(6)),
    "Tomates": [0, 1, 2, 3],
    "Favoris": [0, 3, 5],
}
PHOTO_TIPS = [
    {"title": "Photographiez une seule feuille",
     "text": "L'IA se concentre mieux sur une feuille isolée.",
     "bad": "leaf_yellow", "good": "leaf_hand"},
    {"title": "Utilisez une bonne lumière",
     "text": "Privilégiez la lumière du jour, sans ombre marquée.",
     "bad": "leaf_dark", "good": "leaf_hand"},
    {"title": "Évitez les photos floues",
     "text": "Restez immobile et touchez l'écran pour faire la mise au point.",
     "bad": "leaf_blur_small", "good": "leaf_hand"},
    {"title": "Montrez les zones affectées",
     "text": "Approchez-vous des taches et des parties jaunies.",
     "bad": "field_wide", "good": "septoria_closeup"},
]

ANALYSIS_STEPS = [
    "Vérification de l'image",
    "Reconnaissance de la tomate",
    "Votre tomate est-elle malade ?",
    "Préparation des résultats",
]

ACTIVITIES = [
    ("Agriculteur", "tractor"),
    ("Jardinier", "sprout"),
    ("Technicien agricole", "flask"),
    ("Étudiant", "cap"),
]
OTHER_ACTIVITY = ("Autre", "ellipsis")

REGIONS = [
    "Fès-Meknès, Maroc",
    "Rabat-Salé-Kénitra, Maroc",
    "Souss-Massa, Maroc",
    "Marrakech-Safi, Maroc",
    "Oriental, Maroc",
]

CROPS = [
    ("Ronde", "🍅"), ("Cerise", "🍒"), ("Cœur de bœuf", "🍅"),
    ("Roma", "🍅"), ("Grappe", "🍅"), ("Cocktail", "🍅"),
]

DIAL_CODES = ["+212", "+213", "+216", "+33", "+34"]
