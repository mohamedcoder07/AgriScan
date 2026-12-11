"""AgriScan – point d'entrée du frontend Streamlit.

Lancement (2 terminaux) :
    uvicorn backend.main:app --reload     # backend FastAPI
    streamlit run app.py                  # frontend
"""
from __future__ import annotations

import streamlit as st

from agriscan import api, router, state
from agriscan.config import API_URL, APP_TITLE
from agriscan.ui import theme

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🌱",
    layout="centered",
    initial_sidebar_state="collapsed",
)


def _demo_sidebar() -> None:
    """Menu de démonstration : permet d'ouvrir directement n'importe quelle frame."""
    with st.sidebar:
        st.markdown("### 🌱 AgriScan · démo")
        st.caption("Accès direct à chaque écran de la maquette.")
        labels = state.SCREENS
        current = state.current()
        st.session_state["demo_screen_select"] = current  # reste synchronisé avec la navigation
        choice = st.selectbox(
            "Écran",
            options=list(labels),
            format_func=lambda k: labels[k],
            key="demo_screen_select",
        )
        if choice != current:
            state.go(choice)
            st.rerun()
        st.radio(
            "Variante de l'accueil",
            options=["v2", "v1"],
            format_func=lambda v: "Frame p.8 (complète)" if v == "v2" else "Frame p.2 (simple)",
            key="home_variant",
        )
        st.divider()
        _backend_panel()
        if st.button("↺ Réinitialiser la démo", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


def _backend_panel() -> None:
    """État du backend FastAPI + contenu de la base de données (pour la démonstration)."""
    st.caption("Backend & base de données")
    status = api.health()
    if status is None:
        st.error("Backend arrêté.\n\nLancez : `uvicorn backend.main:app --reload`")
        return
    st.success("Backend FastAPI connecté")
    st.markdown(f"{'✅ Gemini configuré' if status['gemini'] else '⚠️ Gemini non configuré (.env)'}"
                f" · [Swagger]({API_URL}/docs)")
    if st.toggle("🗄️ Voir la base de données"):
        tables = api.database()
        st.markdown("**Table `users`**")
        st.dataframe(tables["users"], hide_index=True)
        st.markdown("**Table `analyses`**")
        st.dataframe(tables["analyses"], hide_index=True)


def main() -> None:
    state.init()
    theme.inject_css()
    if st.query_params.get("debug") == "1":
        theme.show_hitboxes()
    _demo_sidebar()
    router.render_current()


main()
