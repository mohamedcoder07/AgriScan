"""Chargement des feuilles de style et réglages globaux de la page."""
from __future__ import annotations

import re

import streamlit as st

from ..config import STYLES_DIR

# Ordre de chargement : socle → composants → écrans
_CSS_FILES = ("base.css", "components.css", "auth.css", "home.css", "scan.css", "result.css")


def _minify(css: str) -> str:
    """Supprime commentaires et sauts de ligne.

    Indispensable : `st.markdown` interprète les lignes vides comme la fin d'un
    bloc HTML, ce qui casserait la feuille de style.
    """
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    return re.sub(r"\s*([{};,>])\s*", r"\1", css).strip()


def _stylesheet() -> str:
    """Relit les CSS à chaque exécution (fichiers courts) : les modifications sont prises en compte au rafraîchissement."""
    parts = []
    for name in _CSS_FILES:
        path = STYLES_DIR / name
        if path.exists():
            parts.append(path.read_text(encoding="utf-8"))
    return _minify("\n".join(parts))


def inject_css() -> None:
    st.markdown(f"<style>{_stylesheet()}</style>", unsafe_allow_html=True)


def show_hitboxes() -> None:
    """Mode diagnostic (`?debug=1`) : affiche en rouge les zones réellement cliquables."""
    st.markdown(
        '<style>[class*="st-key-btn-"] button{opacity:1 !important;background:rgba(255,0,0,.28) !important;'
        'outline:1px solid #f00 !important;color:transparent !important;}</style>',
        unsafe_allow_html=True,
    )


def set_background(color: str, pad_bottom: int | None = None) -> None:
    """Définit la couleur de fond de l'écran courant (variable CSS --page-bg).

    `pad_bottom` remplace l'espace réservé en bas de page (0 pour les écrans
    plein cadre qui n'ont pas de barre de navigation flottante).
    """
    extra = ""
    if pad_bottom is not None:
        extra = f'[data-testid="stMainBlockContainer"],.block-container{{padding-bottom:{pad_bottom}px !important;}}'
    st.markdown(f"<style>:root{{--page-bg:{color};}}{extra}</style>", unsafe_allow_html=True)
