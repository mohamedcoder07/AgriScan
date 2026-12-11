"""Écran 14 – Résultat de l'analyse."""
from __future__ import annotations

import streamlit as st

from .. import actions, data, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _severity_bar(level: int) -> str:
    tones = ["yellow", "orange", "red"]
    return "".join(f'<i class="{tones[i] if i < level else ""}"></i>' for i in range(3))


def _share() -> None:
    ui.toast("Lien de partage copié (simulation).", "🔗")


def render() -> None:
    theme.set_background("#f2f2ef")
    diag = state.current_diagnosis()
    photo = st.session_state.photo or services.photo_from_static(diag.hero_image, "gallery")
    disease = diag.status == "disease"

    with ui.stack("bleed-result"):
        ui.topbar("result", left=("arrow-left", state.back, ("home",)), right=("share", _share, ()),
                  center="Résultat de l'analyse", variant="glass", dark=True, overlay=True)
        marker = f'<span class="marker-label">{icon("pin", 11, 2.4)}Taches détectées</span>' if disease else ""
        rings = '<i class="ring ring--a"></i><i class="ring ring--b"></i>' if disease else ""
        ui.html(f'<div class="result-hero full" style="background-image:url(\'{photo.url}\')">{rings}{marker}</div>')

    # Le verdict : malade ou sain ? (c'est LA réponse attendue de l'application), formulé de façon générale
    if disease:
        verdict = ("sick", "alert", "Votre cas présente une anomalie ou une maladie")
    else:
        verdict = ("ok", "check", "Votre cas ne présente aucune anomalie")
    head_badge = (f'<div class="verdict verdict--{verdict[0]}"><span class="verdict__ic">{icon(verdict[1], 20, 2.4)}</span>'
                  f'<span><small>Résultat de l\'analyse</small><b>{verdict[2]}</b></span></div>')
    pct_tone = "" if disease else "is-ok"
    severity_color = "sev--" + ("ok" if not disease else "warn")
    type_row = f'<div class="kv-row"><span>Type de maladie</span><b>{diag.kind}</b></div>' if disease else ""
    ui.html(
        f'<div class="result-card"><div>{head_badge}</div>'
        f'<div class="kv-row"><span>{"Maladie probable" if disease else "État"}</span><b>{diag.name if disease else "Aucune anomalie"}</b></div>'
        f'{type_row}'
        f'<div class="metrics2"><div class="m2"><small>Indice de confiance</small><b>{diag.confidence} %</b>'
        f'<div class="bar {pct_tone}"><span style="width:{diag.confidence}%"></span></div></div>'
        f'<div class="m2"><small>Gravité estimée</small><b class="{severity_color}">{diag.severity}</b>'
        f'<div class="segs">{_severity_bar(diag.severity_level)}</div></div></div>'
        f'<p class="card-text card-text--dark">{diag.summary}</p></div>'
    )
    ui.spacer(10)
    ui.cta("reco", "Voir les recommandations", "sprout", state.go, ("recommendations",))
    ui.spacer(8)
    saved = st.session_state.saved_current
    with st.container(key="result-actions", horizontal=True, gap="small"):
        ui.flat_button("learn", "En savoir plus", "book", state.go, ("detail",), variant="white", extra_cls="fbtn--tight")
        ui.flat_button("save", "Analyse enregistrée" if saved else "Enregistrer l'analyse", "bookmark",
                       actions.save_current_analysis, variant="white", extra_cls="fbtn--tight")
    note = "Ce résultat est une estimation générée par l'IA. Consultez un spécialiste pour confirmer le diagnostic."
    ui.html(f'<div class="disclaimer">{icon("info", 14, 2)}<span>{note}</span></div>')
