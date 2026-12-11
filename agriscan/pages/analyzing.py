"""Écran 13 – Analyse en cours : animation, puis appel du backend (qui interroge Gemini)."""
import time

import streamlit as st

from .. import ai, api, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon
from ..ui.progress import panel

# (pourcentage, étapes terminées)
ANIMATION = [(8, 0), (30, 1), (55, 2), (75, 2)]
WAITING = (92, 3)  # affiché tant que Gemini n'a pas répondu
FINISHED = (100, 4)


def render() -> None:
    theme.set_background("#1a2511", pad_bottom=0)
    photo = st.session_state.photo or services.photo_from_static("leaf_scan", "camera")

    ui.topbar(
        "analyzing", left=("x", state.back, ("scan",)), variant="dark", dark=True,
        center=f'<span class="secure secure--ai">{icon("wand", 12, 2.2)}AgriScan IA</span>',
    )
    ui.html(
        '<h1 class="title-xl title-xl--center">Analyse en cours</h1>'
        '<p class="subtitle subtitle--center">Notre intelligence artificielle examine votre tomate.</p>'
        f'<div class="scan-card" style="background-image:url(\'{photo.url}\')"><b class="scanline"></b>'
        '<i class="ring ring--a"></i><i class="ring ring--b"></i><i class="ring ring--c"></i>'
        '<span class="ai-tag ai-tag--sm"><i></i>3 zones examinées</span></div><div style="height:14px"></div>'
    )

    progress = st.empty()
    for pct, done in ANIMATION:
        progress.html(panel(pct, done))
        time.sleep(0.5)

    # 1. Le frontend envoie la photo au backend FastAPI (qui interroge Gemini)
    progress.html(panel(*WAITING))
    try:
        result = api.analyze(services.photo_bytes(photo))
    except api.ApiError as err:
        st.session_state.ai_error = str(err)  # le message sera affiché par l'écran Aperçu
        state.back("preview")
        st.rerun()

    # 2. On garde la réponse : brute (pour la base de données) et prête à afficher
    st.session_state.ai_result = result
    st.session_state.diagnosis = ai.to_diagnosis(result, photo.url)

    progress.html(panel(*FINISHED))
    time.sleep(0.5)
    state.go("result")
    st.rerun()
