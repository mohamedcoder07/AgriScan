"""Écran 4 – « Faisons connaissance » (étape 2 sur 2)."""
from __future__ import annotations

import streamlit as st

from .. import data, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _finish() -> None:
    st.session_state.authenticated = True
    st.session_state.history = []
    st.session_state.screen = "home"


def _add_crop() -> None:
    st.toast("L'ajout de variétés personnalisées n'est pas disponible dans la démo.", icon="🌱")


def _activity_card(name: str, ic: str, *, wide: bool = False) -> None:
    selected = st.session_state.activity == name
    cls = "act is-on" if selected else "act"
    radio = icon("check", 11, 3) if selected else ""
    if wide:
        markup = (f'<div class="{cls} act--wide"><span class="act__ic">{icon(ic, 18)}</span>'
                  f'<span class="act__name">{name}</span><span class="act__radio">{radio}</span></div>')
    else:
        markup = (f'<div class="{cls}"><span class="act__ic">{icon(ic, 18)}</span><span class="act__radio">{radio}</span>'
                  f'<span class="act__name">{name}</span></div>')
    ui.clickable(markup, f"act-{ic}", state.set_value, ("activity", name), label=name)


def render() -> None:
    theme.set_background("#f2f2ef")
    ui.topbar(
        "onboarding", left=("arrow-left", state.back, ("register",)),
        center='<div class="steps steps--center"><i class="on"></i><i class="on"></i></div>',
        right_html='<span class="pass-pill">Passer</span>',
    )
    ui.hotspot("skip", "right", _finish, label="Passer")
    ui.html('<div class="px" style="margin-top:14px"><small class="eyebrow">Étape 2 sur 2</small>'
            '<h1 class="title-xl">Faisons connaissance</h1>'
            '<p class="subtitle">Personnalisez votre expérience AgriScan.</p></div>'
            '<h2 class="section-title px" style="margin:20px 0 10px">Quelle est votre activité ?</h2>')

    for left, right in ((data.ACTIVITIES[0], data.ACTIVITIES[1]), (data.ACTIVITIES[2], data.ACTIVITIES[3])):
        c1, c2 = st.columns(2, gap="small")
        with c1:
            _activity_card(*left)
        with c2:
            _activity_card(*right)
    _activity_card(*data.OTHER_ACTIVITY, wide=True)

    ui.html('<h2 class="section-title px" style="margin:22px 0 10px">Votre région</h2>')
    ui.field_icon_css("region", "pin", select=True)
    st.selectbox("Région", data.REGIONS, key="region", label_visibility="collapsed")

    count = len(st.session_state.crops)
    ui.html(f'<div class="row between px" style="margin:22px 0 10px"><h2 class="section-title">Vos variétés de tomates</h2>'
            f'<small class="muted-xs">{count} sélectionnée{"s" if count > 1 else ""}</small></div>')
    with st.container(key="crop-chips", horizontal=True, gap="small"):
        for i, (name, emoji) in enumerate(data.CROPS):
            on = name in st.session_state.crops
            ui.clickable(f'<span class="chip {"is-on" if on else ""}"><span>{emoji}</span>{name}</span>',
                         f"crop-{i}", state.toggle_in_list, ("crops", name), label=name)
        ui.clickable(f'<span class="chip chip--add">{icon("plus", 12, 2.4)}Ajouter</span>', "crop-add",
                     _add_crop, label="Ajouter")
    ui.spacer(20)
    ui.cta("continue", "Continuer", "arrow-right", _finish)
    ui.clickable('<p class="muted-center muted-center--tight">Passer cette étape</p>', "skip-step", _finish,
                 label="Passer cette étape")
