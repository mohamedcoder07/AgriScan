"""Écran 9 – Importer une photo (galerie + fichier)."""
from __future__ import annotations

import streamlit as st

from .. import actions, data, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _toast_albums() -> None:
    ui.toast("Un seul album est disponible dans la démonstration.", "🖼️")


def _handle_upload(uploaded) -> None:
    """Analyse le fichier importé puis passe à l'aperçu (ou à l'écran d'erreur)."""
    try:
        photo = services.photo_from_upload(uploaded.getvalue())
    except Exception:  # fichier corrompu / format non géré
        st.toast("Ce fichier n'est pas une image valide (JPG ou PNG).", icon="⚠️")
        st.session_state.uploader_n += 1
        return
    st.session_state.uploader_n += 1  # réinitialise le sélecteur de fichier
    actions.use_photo(photo)
    st.rerun()


def render() -> None:
    theme.set_background("#f2f2ef")
    ui.topbar("import", left=("arrow-left", state.back, ("home",)), center="Nouvelle analyse",
              right=("camera", actions.start_scan, ()))
    ui.html('<h1 class="title-xl px" style="margin-top:14px">Importer une photo</h1>'
            '<p class="subtitle px">Sélectionnez une photo de vos tomates.</p><div style="height:16px"></div>')

    # Zone de dépôt : carte HTML + vrai st.file_uploader invisible superposé
    with st.container(key=f"ck-upload"):
        ui.html(f'<div class="upload"><span class="upload__ic">{icon("upload-cloud", 20, 2)}</span>'
                '<span class="upload__txt"><b>Parcourir vos fichiers</b><small>JPG ou PNG · 10 Mo maximum</small></span>'
                f'<span class="upload__go">{icon("chevron-right", 15, 2)}</span></div>')
        uploaded = st.file_uploader("Importer une image", type=["jpg", "jpeg", "png"],
                                    key=f"uploader-{st.session_state.uploader_n}", label_visibility="collapsed")
    if uploaded is not None:
        _handle_upload(uploaded)

    with st.container(key="sec-head", horizontal=True, vertical_alignment="center"):
        ui.html('<h2 class="section-title px" style="margin-top:22px">Galerie de photos</h2>')
        ui.clickable(f'<span class="chip-link" style="margin-top:22px">Albums{icon("chevron-down", 12, 2.4)}</span>',
                     "albums", _toast_albums, label="Albums")

    with st.container(key="gallery-tabs", horizontal=True, gap="small"):
        for tab in data.GALLERY_TABS:
            on = st.session_state.gallery_tab == tab
            ui.clickable(f'<span class="tab {"is-on" if on else ""}">{tab}</span>', f"tab-{tab}",
                         state.set_value, ("gallery_tab", tab), label=tab)

    ui.html('<p class="muted-xs px" style="margin:16px 0 8px">Photos récentes · Aujourd\'hui</p>')
    indices = data.GALLERY_FILTERS[st.session_state.gallery_tab]
    selected = st.session_state.gallery_sel
    if selected not in indices:
        selected = indices[0]
        st.session_state.gallery_sel = selected
    for row in range(0, len(indices), 3):
        cols = st.columns(3, gap="small")
        for col, idx in zip(cols, indices[row:row + 3]):
            with col:
                on = idx == selected
                mark = icon("check", 11, 3.2) if on else ""
                ui.clickable(
                    f'<div class="tile {"is-on" if on else ""}" style="background-image:url(\'{services.image_url(data.GALLERY_PHOTOS[idx])}\')">'
                    f'<span class="tile__check">{mark}</span></div>',
                    f"tile-{idx}", actions.select_gallery, (idx,), label=f"Photo {idx + 1}")
        ui.spacer(8)

    ui.html(f'<div class="tip-mint">{icon("sun", 15, 2)}<span>Choisissez une photo nette et bien éclairée.</span></div>')
    ui.cta("use-photo", "Utiliser cette photo", "image", actions.use_gallery_selection, floating=True,
           thumb=services.image_url(data.GALLERY_PHOTOS[selected]))
