"""Écran 11 – Aperçu de la photo (« Vérifiez votre photo »)."""
from __future__ import annotations

import streamlit as st

from .. import actions, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _crop_toast() -> None:
    ui.toast("Le recadrage n'est pas disponible dans la démonstration.", "✂️")


def render() -> None:
    theme.set_background("#f2f2ef")
    photo: services.Photo | None = st.session_state.photo
    if photo is None:  # accès direct (lien profond) : photo d'exemple
        photo = services.photo_from_static("leaf_scan", "camera")
        st.session_state.photo = photo
    zoom = st.session_state.preview_zoom
    if st.session_state.ai_error:  # échec de l'analyse précédente
        st.toast(st.session_state.ai_error, icon="⚠️", duration="long")
        st.session_state.ai_error = None

    ui.topbar("preview", left=("arrow-left", state.back, ("scan",)), center="Aperçu de la photo",
              right=("trash", actions.discard_photo, ()))
    ui.html('<h1 class="title-xl px" style="margin-top:14px">Vérifiez votre photo</h1><div style="height:14px"></div>')
    with ui.stack("pv-card"):
        ui.photo_card(
            photo.url, photo.quality, zoom=zoom, tools=True,
            top_left=f'<span class="photo-card__time">{icon("camera", 11, 2.4)}Prise à {photo.taken_at}</span>',
        )
        ui.hotspot("zin", "right", actions.zoom, (0.25,), label="Zoom avant")
        ui.hotspot("zout", "right", actions.zoom, (-0.25,), label="Zoom arrière")
        ui.hotspot("crop", "right", _crop_toast, label="Recadrer")
    ui.html(f'<div class="quality-row"><span class="quality-row__ic quality-row__ic--ok">{icon("check", 14, 3)}</span>'
            '<span><b>Bonne qualité d\'image</b><small>Assurez-vous que les zones affectées sont bien visibles.</small></span></div>')
    ui.spacer(10)
    ui.cta("analyse", "Lancer l'analyse", "wand", actions.start_analysis)
    ui.spacer(10)
    ui.flat_button("retake", "Reprendre la photo", "rotate", actions.start_scan, variant="white")
