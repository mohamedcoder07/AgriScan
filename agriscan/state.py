"""État de session et navigation entre les écrans."""
from __future__ import annotations

from typing import Any

import streamlit as st

from . import data

# Identifiant d'écran -> libellé affiché dans le menu de démonstration
SCREENS: dict[str, str] = {
    "welcome": "01 · Bienvenue",
    "login": "02 · Connexion",
    "register": "03 · Inscription (1/2)",
    "onboarding": "04 · Faisons connaissance (2/2)",
    "forgot": "05 · Mot de passe oublié",
    "home": "06 · Accueil",
    "permission": "07 · Permission caméra",
    "scan": "08 · Scanner une tomate",
    "import": "09 · Importer une photo",
    "guide": "10 · Guide photo",
    "preview": "11 · Aperçu de la photo",
    "quality": "12 · Qualité insuffisante",
    "analyzing": "13 · Analyse en cours",
    "result": "14 · Résultat de l'analyse",
    "detail": "15 · Détails de la maladie",
    "recommendations": "16 · Recommandations (hors PDF)",
    "history": "17 · Historique (hors PDF)",
    "profile": "18 · Profil (hors PDF)",
}

# Écrans pour lesquels « retour » ne doit pas empiler d'historique
_NO_HISTORY = {"analyzing"}

DEFAULT_STATE: dict[str, Any] = {
    "screen": "welcome",
    "history": [],
    "authenticated": False,
    "camera_granted": False,
    "camera_n": 0,  # change à chaque prise de vue → redémarre le widget caméra
    "home_variant": "v2",  # "v1" = frame p.2, "v2" = frame p.8
    "photo": None,  # voir services.Photo
    "gallery_tab": "Récentes",
    "gallery_sel": 0,
    "activity": "Agriculteur",
    "crops": ["Ronde", "Cerise", "Roma"],
    "user": None,  # {"id", "full_name", "email"} renvoyé par le backend après connexion
    "saved_analyses": None,  # historique chargé depuis la base de données (None = pas encore chargé)
    "saved_current": False,
    "preview_zoom": 1.0,
    "uploader_n": 0,
    "region": "Fès-Meknès, Maroc",
    "bookmarked": False,
    "ai_result": None,  # réponse brute de Gemini (dict), à enregistrer en base
    "diagnosis": None,  # la même réponse, prête à afficher (data.Diagnosis)
    "ai_error": None,  # message d'erreur à afficher après un échec d'analyse
    "show_password_reset_sent": False,
}


def init() -> None:
    """Initialise les clés manquantes puis applique le lien profond ?screen=."""
    first_run = "screen" not in st.session_state
    for key, value in DEFAULT_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = list(value) if isinstance(value, list) else value
    if first_run:
        requested = st.query_params.get("screen")
        if requested in SCREENS:
            st.session_state.screen = requested
            if requested not in ("welcome", "login", "register", "forgot", "onboarding"):
                st.session_state.authenticated = True


def current() -> str:
    return st.session_state.screen


def current_diagnosis() -> data.Diagnosis:
    """Diagnostic affiché (un exemple si on arrive directement sur l'écran par lien)."""
    return st.session_state.diagnosis or data.DIAGNOSES["septoriose"]


def go(screen: str, *, replace: bool = False) -> None:
    """Navigue vers `screen`. À utiliser comme callback `on_click`."""
    if screen not in SCREENS:
        raise ValueError(f"Écran inconnu : {screen}")
    here = st.session_state.screen
    if not replace and here != screen and here not in _NO_HISTORY:
        st.session_state.history.append(here)
    st.session_state.screen = screen


def back(default: str = "home") -> None:
    """Retourne à l'écran précédent (ou `default` si l'historique est vide)."""
    history: list[str] = st.session_state.history
    st.session_state.screen = history.pop() if history else default


def set_value(key: str, value: Any) -> None:
    st.session_state[key] = value


def toggle_in_list(key: str, value: Any) -> None:
    items: list = st.session_state[key]
    if value in items:
        items.remove(value)
    else:
        items.append(value)
