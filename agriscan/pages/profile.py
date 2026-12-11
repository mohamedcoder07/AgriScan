"""Écran 18 – Profil (non présent dans le PDF : même langage visuel)."""
from __future__ import annotations

import streamlit as st

from .. import actions, data
from ..services import image_url
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def render() -> None:
    theme.set_background("#f2f2ef")
    user = data.USER
    rows = [
        ("pin", "Région", st.session_state.region),
        ("tractor", "Activité", st.session_state.activity),
        ("sprout", "Cultures", ", ".join(st.session_state.crops) or "Aucune"),
        ("phone", "Téléphone", f'{user["dial_code"]} {user["phone"]}'),
    ]
    items = "".join(
        f'<div class="benefit"><span>{icon(ic, 14, 2.2)}</span><div class="kv"><small>{k}</small><b>{v}</b></div></div>'
        for ic, k, v in rows
    )
    ui.html(
        f'{ui.status_bar()}<div style="height:6px"></div><h1 class="title-xl px">Profil</h1>'
        f'<div class="profile-card"><span class="avatar avatar--lg" style="background-image:url(\'{image_url(user["avatar"])}\')"></span>'
        f'<div><b>{user["full_name"]}</b><small>{user["email"]}</small></div></div>'
        f'<div class="card card--list">{items}</div><div style="height:16px"></div>'
    )
    ui.flat_button("logout", "Se déconnecter", "logout", actions.sign_out, variant="white")
    ui.bottom_nav("profile", actions.navigate_tab)
