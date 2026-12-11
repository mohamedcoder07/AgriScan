"""Écran 15 – Détails de la maladie."""
from __future__ import annotations

import streamlit as st

from .. import data, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _toggle_bookmark() -> None:
    st.session_state.bookmarked = not st.session_state.bookmarked
    ui.toast("Maladie ajoutée aux favoris." if st.session_state.bookmarked else "Retirée des favoris.", "🔖")


def render() -> None:
    theme.set_background("#f2f2ef")
    diag = state.current_diagnosis()
    n = max(len(diag.affected), 1)
    hero = diag.hero_url or services.image_url(diag.hero_image)

    with ui.stack("bleed-detail"):
        ui.topbar("detail", left=("arrow-left", state.back, ("result",)), right=("bookmark", _toggle_bookmark, ()),
                  center="Détails de la maladie", variant="glass", dark=True, overlay=True)
        ui.html(
            f'<div class="detail-hero full" style="background-image:url(\'{hero}\')">'
            f'<span class="detail-hero__zoom">{icon("zoom-in", 13, 2.2)}Vue rapprochée</span>'
            f'<span class="detail-hero__count">1 / {n}</span></div>'
        )

    ui.html(
        f'<h1 class="title-xl px" style="margin-top:16px">{diag.name}</h1>'
        f'<p class="latin px">{diag.latin}</p>'
        f'<div class="row px" style="gap:8px;margin-top:10px">{ui.badge(diag.kind, "green", dot=False, ic="bug")}'
        f'<span class="badge badge--plain">{diag.plant_emoji} {diag.plant}</span></div>'
    )
    if diag.affected:
        pics = "".join(f'<span style="background-image:url(\'{services.image_url(i)}\')"></span>' for i in diag.affected)
        ui.html(f'<h2 class="section-title px" style="margin:20px 0 10px">Feuilles affectées</h2><div class="pics">{pics}</div>')

    ui.html(
        f'<div class="card card--about"><div class="row" style="gap:10px"><span class="sq">{icon("book", 15, 2.2)}</span>'
        f'<b>À propos de la maladie</b></div><p class="card-text">{diag.about}</p></div>'
    )
    if diag.symptoms:
        rows = "".join(
            f'<div class="sym"><span class="sym__ic sym__ic--{s.tone}">{icon(s.icon, 15, 2.2)}</span>{s.label}</div>'
            for s in diag.symptoms)
        ui.html(f'<div class="card card--sym"><h3 class="card-title">Symptômes fréquents</h3>{rows}</div>')
    if diag.factors:
        tiles = "".join(f'<div class="factor">{icon(f.icon, 15, 2.2)}<span>{f.label}</span></div>' for f in diag.factors)
        ui.html(f'<div class="card-dark"><h3>{icon("rain", 16, 2.2)}Facteurs favorisant la maladie</h3>'
                f'<div class="factors">{tiles}</div></div>')
    ui.cta("discover", "Découvrir les recommandations", "sprout", state.go, ("recommendations",), floating=True)
