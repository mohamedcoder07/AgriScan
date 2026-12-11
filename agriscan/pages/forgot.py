"""Écran 5 – Mot de passe oublié."""
from __future__ import annotations

import streamlit as st

from .. import data, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _send() -> None:
    email = st.session_state.get("forgot-email", "").strip()
    if "@" not in email:
        st.toast("Saisissez une adresse e-mail valide.", icon="⚠️")
        return
    st.session_state.show_password_reset_sent = True
    st.toast("Lien de réinitialisation envoyé.", icon="📨")


def render() -> None:
    theme.set_background("#f2f2ef")
    ui.topbar("forgot", left=("arrow-left", state.back, ("login",)), center="Réinitialisation")
    ui.html(
        f'<div class="forgot-hero" style="background-image:url(\'/app/static/images/hand_leaf.jpg\')">'
        f'<span class="forgot-hero__key"><span>{icon("key", 20, 2.4)}</span></span></div>'
        '<h1 class="title-xl px" style="margin-top:22px">Mot de passe oublié ?</h1>'
        '<p class="subtitle px">Saisissez votre adresse e-mail pour recevoir un lien de réinitialisation.</p>'
        '<div style="height:16px"></div>'
    )
    ui.text_field("forgot-email", "Adresse e-mail", "mail", default=data.USER["email"])
    if st.session_state.show_password_reset_sent:
        ui.html(f'<div class="notice">{icon("check", 14, 2.6)}<span>Un lien a été envoyé à '
                f'<b>{st.session_state["forgot-email"]}</b>.</span></div>')
    ui.spacer(14)
    ui.cta("send-link", "Envoyer le lien", "send", _send)
    ui.spacer(10)
    ui.flat_button("back-login", "Retour à la connexion", "arrow-left", state.go, ("login",), variant="white")
