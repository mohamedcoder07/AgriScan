"""Écran 3 – Création de compte (étape 1 sur 2)."""
from __future__ import annotations

import streamlit as st

from .. import actions, data, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _submit() -> None:
    ss = st.session_state
    if not ss.get("reg-name", "").strip():
        st.toast("Indiquez votre nom complet.", icon="⚠️")
    elif "@" not in ss.get("reg-email", ""):
        st.toast("Saisissez une adresse e-mail valide.", icon="⚠️")
    elif len(ss.get("reg-password", "")) < 6:
        st.toast("Le mot de passe doit contenir au moins 6 caractères.", icon="⚠️")
    elif ss.get("reg-password") != ss.get("reg-confirm"):
        st.toast("Les mots de passe ne correspondent pas.", icon="⚠️")
    elif not ss.get("reg-terms"):
        st.toast("Acceptez les conditions d'utilisation pour continuer.", icon="⚠️")
    else:
        actions.sign_up(ss["reg-name"].strip(), ss["reg-email"].strip(), ss["reg-password"])


def render() -> None:
    theme.set_background("#f2f2ef")
    ui.topbar("register", left=("arrow-left", state.back, ("welcome",)), center=ui.logo("white"))
    ui.html(
        '<div class="steps"><i class="on"></i><i></i><span>Étape 1 sur 2</span></div>'
        '<h1 class="title-xl px">Créer votre compte</h1>'
        '<p class="subtitle px">Prenez soin de vos tomates avec AgriScan.</p><div style="height:16px"></div>'
    )
    ui.text_field("reg-name", "Nom complet", "user", placeholder="Ex. Karim Alaoui")
    ui.text_field("reg-email", "Adresse e-mail", "mail", placeholder="vous@exemple.com")

    # Téléphone : indicatif + numéro dans une même pilule
    ui.html('<div class="field-label">Numéro de téléphone</div>')
    with st.container(key="phone-row", horizontal=True, vertical_alignment="center", gap=None):
        st.selectbox("Indicatif", data.DIAL_CODES, key="reg-dial", label_visibility="collapsed")
        st.text_input("Téléphone", key="reg-phone", label_visibility="collapsed", placeholder="6 12 34 56 78")

    ui.text_field("reg-password", "Mot de passe", "lock", password=True)
    score, label = ui.password_strength(st.session_state.get("reg-password", ""))
    segments = "".join(f'<i class="{"on" if i < score else ""}"></i>' for i in range(4))
    ui.html(f'<div class="strength strength--{min(score, 4)}"><div class="strength__bar">{segments}</div>'
            f'<span>{label}</span></div>')

    ui.text_field("reg-confirm", "Confirmation du mot de passe", "lock", password=True)
    match = bool(st.session_state.get("reg-confirm")) and st.session_state.get("reg-confirm") == st.session_state.get("reg-password")
    if st.session_state.get("reg-confirm"):
        text = "Les mots de passe correspondent." if match else "Les mots de passe ne correspondent pas."
        ui.html(f'<p class="hint {"hint--ok" if match else "hint--ko"}">{text}</p>')
        border = "#4a6623" if match else "#db2525"
        st.markdown(f'<style>.st-key-reg-confirm [data-baseweb="input"]{{border-color:{border} !important;}}</style>',
                    unsafe_allow_html=True)

    with ui.stack("terms-card"):
        st.checkbox("J'accepte les **conditions d'utilisation** et la **politique de confidentialité**.",
                    value=True, key="reg-terms")
    ui.spacer(14)
    ui.cta("register", "Créer mon compte", "sprout", _submit)
    ui.html('<p class="muted-center">Vous avez déjà un compte ?</p>')
    ui.clickable('<div class="link-center"><span class="link link--ink">Se connecter</span></div>',
                 "to-login", state.go, ("login",), label="Se connecter")
