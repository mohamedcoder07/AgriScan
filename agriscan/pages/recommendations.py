"""Écran 16 – Recommandations (non présent dans le PDF : même langage visuel)."""
from __future__ import annotations

import streamlit as st

from .. import actions, data, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def render() -> None:
    theme.set_background("#f2f2ef")
    diag = state.current_diagnosis()
    ui.topbar("reco", left=("arrow-left", state.back, ("result",)), center="Recommandations")
    steps = "".join(
        f'<div class="reco"><span class="reco__n">{i}</span><span class="reco__ic">{icon(ic, 16, 2.1)}</span>'
        f'<span><b>{title}</b><small>{text}</small></span></div><div style="height:8px"></div>'
        for i, (ic, title, text) in enumerate(diag.recommendations, 1)
    )
    ui.html(
        f'<h1 class="title-xl px" style="margin-top:14px">Que faire ?</h1>'
        f'<p class="subtitle px">Actions conseillées pour {diag.plant_emoji} {diag.plant.lower()} — {diag.name.lower()}.</p>'
        f'<div style="height:16px"></div>{steps}'
    )
    ui.spacer(6)
    ui.cta("home", "Retour à l'accueil", "home", state.go, ("home",))
    ui.spacer(10)
    ui.flat_button("save", "Enregistrer l'analyse", "bookmark", actions.save_current_analysis, variant="white")
