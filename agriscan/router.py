"""Table de routage : identifiant d'écran → fonction de rendu."""
from __future__ import annotations

import importlib
from typing import Callable

import streamlit as st

from . import state

# Écrans « plein écran » sans barre de navigation inférieure
_ROUTES: dict[str, str] = {
    "welcome": "welcome",
    "login": "login",
    "register": "register",
    "onboarding": "onboarding",
    "forgot": "forgot",
    "home": "home",
    "permission": "permission",
    "scan": "scan",
    "import": "import_photo",
    "guide": "guide",
    "preview": "preview",
    "quality": "quality",
    "analyzing": "analyzing",
    "result": "result",
    "detail": "detail",
    "recommendations": "recommendations",
    "history": "history",
    "profile": "profile",
}


def _load(screen: str) -> Callable[[], None]:
    module = importlib.import_module(f"agriscan.pages.{_ROUTES[screen]}")
    return module.render


def render_current() -> None:
    screen = state.current()
    st.query_params["screen"] = screen  # lien profond / rafraîchissement
    _load(screen)()
