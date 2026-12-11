"""Écran 2 – Connexion."""
from __future__ import annotations

import streamlit as st

from .. import actions, data, state
from ..ui import components as ui
from ..ui import theme


def _submit() -> None:
    email = st.session_state.get("login-email", "").strip()
    password = st.session_state.get("login-password", "")
    if "@" not in email or "." not in email.split("@")[-1]:
        st.toast("Saisissez une adresse e-mail valide.", icon="⚠️")
    elif not password:
        st.toast("Saisissez votre mot de passe.", icon="⚠️")
    else:
        actions.sign_in(email, password)


def _google() -> None:
    st.toast("Connexion Google simulée : compte de démonstration.", icon="🔐")
    actions.sign_in(data.USER["email"], data.DEMO_PASSWORD)


def render() -> None:
    theme.set_background("#f2f2ef")
    with ui.stack("bleed-login"):
        ui.topbar("login", left=("arrow-left", state.back, ("welcome",)), center=ui.logo("glass"),
                  variant="glass", dark=True, overlay=True)
        ui.html('<div class="hero-img hero-img--login"></div>')
        with ui.stack("bleed-sheet-login"):
            ui.html('<h1 class="title-xl">Heureux de vous retrouver</h1>'
                    '<p class="subtitle">Connectez-vous pour retrouver vos analyses et suivre vos tomates.</p>'
                    '<div style="height:18px"></div>')
            ui.text_field("login-email", "Adresse e-mail", "mail", default=data.USER["email"])
            ui.text_field("login-password", "Mot de passe", "lock", password=True, default=data.DEMO_PASSWORD)
            with st.container(key="login-options", horizontal=True, vertical_alignment="center"):
                st.checkbox("Se souvenir de moi", value=True, key="login-remember")
                ui.clickable('<span class="link link--green">Mot de passe oublié ?</span>', "forgot-link",
                             state.go, ("forgot",), label="Mot de passe oublié")
            ui.spacer(8)
            ui.cta("login", "Se connecter", "login", _submit)
            ui.html('<div class="or"><span>ou</span></div>')
            ui.flat_button("google", "Continuer avec Google", "google", _google, variant="white")
            ui.html('<p class="muted-center">Pas encore de compte ?</p>')
            ui.clickable('<div class="link-center"><span class="link link--ink">Créer un compte</span></div>',
                         "to-register", state.go, ("register",), label="Créer un compte")
