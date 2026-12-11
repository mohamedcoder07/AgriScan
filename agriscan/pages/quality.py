"""Écran 12 – Photo de qualité insuffisante (état d'erreur de l'aperçu)."""
from __future__ import annotations

import streamlit as st

from .. import actions, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon

_TIPS = [
    ("zoom-in", "Rapprochez-vous de la feuille."),
    ("phone", "Stabilisez votre téléphone."),
    ("sun", "Améliorez l'éclairage."),
]


def _headline(q: services.Quality) -> str:
    if q.sharpness == "Faible":
        return "La photo manque de netteté"
    if q.light == "Faible":
        return "La photo est trop sombre"
    return "La photo est de qualité insuffisante"


def render() -> None:
    theme.set_background("#f2f2ef")
    photo: services.Photo | None = st.session_state.photo
    if photo is None or photo.quality.ok:  # accès direct : exemple flou
        photo = services.photo_from_static("leaf_blur", "camera")
        st.session_state.photo = photo

    ui.topbar("quality", left=("arrow-left", state.back, ("scan",)), center="Aperçu de la photo",
              right=("help", state.go, ("guide",)))
    ui.html(f'<h1 class="title-xl px" style="margin-top:14px">{_headline(photo.quality)}</h1><div style="height:14px"></div>')
    ui.photo_card(photo.url, photo.quality,
                  top_left=f'<span class="photo-card__bad">{icon("alert", 12, 2.4)}Qualité insuffisante</span>')
    tips = "".join(f'<div class="benefit"><span>{icon(ic, 14, 2.2)}</span>{text}</div>' for ic, text in _TIPS)
    ui.html(
        f'<div class="quality-row"><span class="quality-row__ic quality-row__ic--ko">{icon("alert-circle", 14, 2.6)}</span>'
        '<span><b>Qualité insuffisante</b><small>Cette image ne permet pas une analyse suffisamment fiable.</small></span></div>'
        f'<div class="card card--list card--titled"><small class="card__kicker">Nos conseils</small>{tips}</div>'
        '<div style="height:14px"></div>'
    )
    ui.cta("retake", "Reprendre la photo", "camera", actions.start_scan)
    ui.spacer(10)
    ui.flat_button("other", "Choisir une autre image", "image", state.go, ("import",), variant="white")
