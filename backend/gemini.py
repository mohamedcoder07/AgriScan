"""Appel à l'API Gemini : on envoie la photo, on reçoit un diagnostic en JSON.

La clé et le modèle sont lus dans le fichier `.env` (GEMINI_API_KEY, GEMINI_MODEL).
Seule la photo est envoyée à Google : aucune donnée personnelle.
"""
import base64
import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()  # lit le fichier .env à la racine du projet

# On décrit le JSON attendu par un exemple : c'est le plus simple à lire et à modifier.
PROMPT = """Tu es un expert des maladies de la tomate. Analyse cette photo d'un plant de tomate
(feuille, tige ou fruit). Réponds uniquement avec un JSON de cette forme (textes en français, phrases courtes) :
{
  "is_tomato": true,
  "plant_part": "feuille",
  "status": "disease",
  "disease_name": "Septoriose",
  "latin_name": "Septoria lycopersici",
  "disease_type": "Maladie fongique",
  "confidence": 90,
  "severity": "Modérée",
  "summary": "Votre cas présente une anomalie ou une maladie : explication en une phrase.",
  "about": "Explication générale de la maladie en 1 ou 2 phrases.",
  "symptoms": [{"label": "Petites taches brunes", "tone": "orange"}],
  "factors": ["Humidité élevée"],
  "recommendations": [{"title": "Retirer les feuilles atteintes", "text": "Une phrase de conseil."}]
}
Règles : is_tomato = false si la photo ne montre pas une tomate (autre plante, objet, personne...).
plant_part = ce que montre la photo : "feuille", "fruit" ou "tige".
Ta mission principale : dire si la tomate est malade ("disease") ou saine ("healthy") dans "status".
Si elle est malade, identifie la maladie la plus probable : disease_name = son nom courant (ex. mildiou,
septoriose, alternariose, fusariose, oïdium, flétrissement bactérien, virus de la mosaïque, pourriture
apicale, carence en calcium, acariens...), latin_name = l'agent responsable, et disease_type = UN type parmi :
"Maladie fongique", "Maladie bactérienne", "Maladie virale", "Carence nutritive", "Ravageur", "Stress environnemental".
Une tomate saine n'a ni nom de maladie ni symptômes (disease_name vide, symptoms = []), mais garde
2 recommandations d'entretien. En cas de doute réel, choisis "disease" et baisse la confidence.
Style des textes : réponds d'une manière générale, comme à un patient, et n'écris pas le mot « tomate »
(dis « votre cas », « la plante » ou « la feuille »). Le champ "summary" commence toujours par
« Votre cas présente une anomalie ou une maladie : » si status = "disease", ou par
« Votre cas ne présente aucune anomalie visible : » si status = "healthy".
severity = "Aucune", "Faible", "Modérée" ou "Élevée". tone = "orange", "yellow" ou "red".
Donne 2 à 4 symptômes, 2 à 3 facteurs et 3 à 4 recommandations. confidence : de 0 à 100, sans exagérer.
Ne donne jamais de dosage de produit : conseille de consulter un technicien agricole."""


class GeminiError(Exception):
    """Erreur avec un message directement affichable à l'utilisateur."""


def is_configured() -> bool:
    return bool(os.getenv("GEMINI_API_KEY") and os.getenv("GEMINI_MODEL"))


def analyze_image(image: bytes, mime: str = "image/jpeg") -> dict:
    """Envoie la photo à Gemini et retourne le diagnostic (dict)."""
    if not is_configured():
        raise GeminiError("Gemini n'est pas configuré : renseignez GEMINI_API_KEY et GEMINI_MODEL dans .env.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{os.environ['GEMINI_MODEL']}:generateContent"
    body = {
        "contents": [{"parts": [
            {"text": PROMPT},
            {"inline_data": {"mime_type": mime, "data": base64.b64encode(image).decode()}},
        ]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4096, "responseMimeType": "application/json"},
    }
    try:
        resp = requests.post(url, json=body, timeout=90, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    except requests.RequestException:
        raise GeminiError("Connexion à Gemini impossible : vérifiez votre accès Internet.")

    if resp.status_code != 200:
        errors = {
            401: "Clé API Gemini invalide.",
            404: "Modèle Gemini introuvable : vérifiez GEMINI_MODEL.",
            429: "Quota Gemini atteint : réessayez dans quelques instants.",
        }
        raise GeminiError(errors.get(resp.status_code, f"Erreur Gemini ({resp.status_code})."))

    try:
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text)
    except (KeyError, IndexError, json.JSONDecodeError):
        raise GeminiError("Gemini n'a pas renvoyé de diagnostic exploitable. Réessayez avec une autre photo.")
