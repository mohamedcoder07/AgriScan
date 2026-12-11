"""Actions métier déclenchées par les boutons (callbacks `on_click`)."""
from __future__ import annotations

import streamlit as st

from . import ai, api, data, services, state


def navigate_tab(target: str) -> None:
    """Navigation par la barre inférieure (le scanner exige la permission caméra)."""
    if target == "scan" and not st.session_state.camera_granted:
        state.go("permission")
    else:
        state.go(target)


def start_scan() -> None:
    """Bouton « Scanner une tomate »."""
    navigate_tab("scan")


def grant_camera() -> None:
    st.session_state.camera_granted = True
    state.go("scan", replace=True)


def use_photo(photo: services.Photo) -> None:
    """Mémorise la photo, puis ouvre l'aperçu (ou l'écran d'erreur si qualité insuffisante)."""
    st.session_state.photo = photo
    st.session_state.preview_zoom = 1.0
    state.go("preview" if photo.quality.ok else "quality")


def use_gallery_selection() -> None:
    names = data.GALLERY_PHOTOS
    use_photo(services.photo_from_static(names[st.session_state.gallery_sel], "gallery"))


def select_gallery(index: int) -> None:
    st.session_state.gallery_sel = index


def start_analysis() -> None:
    """« Lancer l'analyse » : l'écran suivant appelle le backend (qui interroge Gemini)."""
    st.session_state.ai_result = None
    st.session_state.diagnosis = None
    st.session_state.saved_current = False
    state.go("analyzing")


def discard_photo() -> None:
    st.session_state.photo = None
    state.back("scan")


def zoom(delta: float) -> None:
    value = st.session_state.get("preview_zoom", 1.0) + delta
    st.session_state.preview_zoom = max(1.0, min(2.0, round(value, 2)))


def open_analysis(analysis: data.Analysis) -> None:
    """Ouvre le résultat d'une analyse de l'historique."""
    st.session_state.diagnosis = analysis.diagnosis
    st.session_state.photo = services.Photo("upload", None, analysis.image_url, "", services.quality_of_static("leaf_scan"))
    st.session_state.saved_current = True
    state.go("result")


# ───────────────────────────── base de données ─────────────────────────────
def _user_id() -> int:
    """Utilisateur connecté (1 = compte de démo, si on arrive sans connexion via le menu démo)."""
    return (st.session_state.user or {}).get("id", 1)


def load_history() -> None:
    """Charge l'historique de l'utilisateur depuis la base de données (via le backend)."""
    try:
        rows = api.list_analyses(_user_id())
    except api.ApiError:
        rows = []  # backend arrêté : on affiche seulement les exemples
    st.session_state.saved_analyses = [ai.to_analysis(row) for row in rows]


def all_analyses() -> list[data.Analysis]:
    """Analyses de l'utilisateur, lues dans la base de données (chargées une fois par session)."""
    if st.session_state.saved_analyses is None:
        load_history()
    return st.session_state.saved_analyses


def save_current_analysis() -> None:
    """Bouton « Enregistrer l'analyse » : écrit l'analyse dans la base de données."""
    ss = st.session_state
    if ss.saved_current:
        st.toast("Cette analyse est déjà enregistrée.", icon="✅")
    elif ss.ai_result is None:
        st.toast("Seule une analyse réalisée par l'IA peut être enregistrée.", icon="ℹ️")
    else:
        try:
            api.save_analysis(_user_id(), ss.ai_result, services.photo_data_uri(ss.photo))
        except api.ApiError as err:
            st.toast(str(err), icon="⚠️")
            return
        ss.saved_current = True
        load_history()
        st.toast("Analyse enregistrée dans la base de données.", icon="🔖")


# ───────────────────────────── compte ─────────────────────────────
def _start_session(user: dict) -> None:
    st.session_state.user = user
    st.session_state.saved_analyses = None  # l'historique sera rechargé pour cet utilisateur


def sign_in(email: str, password: str) -> None:
    """Connexion : le backend vérifie le mot de passe dans la base de données."""
    try:
        _start_session(api.login(email, password))
    except api.ApiError as err:
        st.toast(str(err), icon="⚠️")
        return
    st.session_state.authenticated = True
    st.session_state.history = []
    state.go("home", replace=True)


def sign_up(full_name: str, email: str, password: str) -> None:
    """Inscription : le backend crée l'utilisateur dans la base de données."""
    try:
        _start_session(api.register(full_name, email, password))
    except api.ApiError as err:
        st.toast(str(err), icon="⚠️")
        return
    state.go("onboarding")


def sign_out() -> None:
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.history = []
    st.session_state.screen = "welcome"
