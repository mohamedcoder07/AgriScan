"""Écran 8 – Scanner une tomate : vraie caméra du navigateur (`st.camera_input`).

Le navigateur demande l'autorisation d'accès à la caméra. Elle n'est accordée
que sur `localhost` ou en HTTPS (voir README pour l'utilisation sur téléphone).
"""
from __future__ import annotations

import streamlit as st

from .. import actions, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _flash_info() -> None:
    ui.toast("Le flash n'est pas pilotable depuis un navigateur.", "⚡")


def _handle_shot(shot) -> None:
    """Analyse la prise de vue puis ouvre l'aperçu (ou « qualité insuffisante »)."""
    st.session_state.camera_n += 1  # le prochain passage redémarre une caméra vierge
    try:
        photo = services.photo_from_upload(shot.getvalue(), source="camera")
    except Exception:
        st.toast("La photo n'a pas pu être lue. Réessayez.", icon="⚠️")
        st.rerun()
        return
    actions.use_photo(photo)
    st.rerun()


def render() -> None:
    theme.set_background("#0b0f08", pad_bottom=0)
    with ui.stack("bleed-scan"):
        ui.topbar(
            "scan", left=("arrow-left", state.back, ("home",)), right=("help", state.go, ("guide",)),
            center="Scanner une tomate", variant="glass", dark=True, overlay=True,
        )
        # Flux vidéo réel + cadre de visée superposé (non cliquable)
        with ui.stack("scan-cam"):
            shot = st.camera_input(
                "Photographier la tomate", key=f"camera-{st.session_state.camera_n}",
                label_visibility="collapsed",
            )
            ui.html(
                '<div class="cam-overlay"><div class="scan-view__hint">' + icon("leaf", 13, 2.2)
                + '<span>Placez une feuille de tomate au centre du cadre.</span></div>'
                '<div class="scanframe scanframe--xl"><i></i><i></i><i></i><i></i></div></div>'
            )
        if shot is not None:
            _handle_shot(shot)

        with ui.stack("scan-panel"):
            ui.html(f'<div class="scan-panel__tip"><span>{icon("sun", 15, 2)}</span>'
                    '<p>Assurez-vous que la feuille est nette et bien éclairée. '
                    'Si la caméra ne démarre pas, autorisez-la dans le navigateur ou utilisez la galerie.</p></div>')
            with st.container(key="scan-controls", horizontal=True, vertical_alignment="center"):
                ui.clickable(
                    '<div class="ctrl"><span class="ctrl__thumb" style="background-image:url(\'/app/static/images/leaf_hand.jpg\')"></span>'
                    '<small>Galerie</small></div>', "gallery", state.go, ("import",), label="Galerie")
                ui.clickable(
                    f'<div class="ctrl"><span class="ctrl__btn">{icon("zap", 18, 2.2)}</span><small>Flash</small></div>',
                    "flash", _flash_info, label="Flash")
