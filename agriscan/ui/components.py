"""Composants visuels réutilisables.

Principe : le rendu est du HTML/CSS (fidélité au PDF) ; l'interaction est
assurée par un vrai `st.button` Streamlit rendu invisible et superposé
(`clickable` / `hotspot`). On profite ainsi de l'état de session et des
callbacks Streamlit sans sacrifier le design.
"""
from __future__ import annotations

from contextlib import contextmanager
from html import escape
from typing import Callable, Iterator, Sequence
from urllib.parse import quote

import streamlit as st

from .. import config
from ..services import image_url
from .icons import chevrons, icon, icon_svg, svg_image


# ─────────────────────────── primitives ───────────────────────────
def html(markup: str) -> None:
    """Affiche du HTML brut (non interprété comme du Markdown)."""
    st.html(markup)


def bg(name: str | None = None, url: str | None = None) -> str:
    """Attribut `style` plaçant une image en fond (nom statique ou URL)."""
    src = url or image_url(name or "leaf_scan")
    return f"style=\"background-image:url('{src}')\""


def clickable(
    markup: str,
    key: str,
    on_click: Callable | None = None,
    args: Sequence = (),
    *,
    label: str = "Ouvrir",
    cls: str = "",
) -> None:
    """Bloc HTML entièrement cliquable (bouton Streamlit invisible superposé)."""
    with st.container(key=f"ck-{key}"):
        if cls:
            markup = f'<div class="{cls}">{markup}</div>'
        st.html(markup)
        st.button(label, key=f"btn-{key}", on_click=on_click, args=tuple(args))


def hotspot(
    key: str,
    side: str,
    on_click: Callable | None = None,
    args: Sequence = (),
    *,
    label: str = "Action",
) -> None:
    """Zone cliquable invisible positionnée en absolu (côté gauche/droite d'une barre)."""
    with st.container(key=f"hs-{side}-{key}"):
        st.button(label, key=f"btn-hs-{side}-{key}", on_click=on_click, args=tuple(args))


@contextmanager
def stack(key: str) -> Iterator[None]:
    """Conteneur nommé (permet de cibler le bloc en CSS via `.st-key-<key>`)."""
    with st.container(key=key):
        yield


# ─────────────────────────── éléments de base ───────────────────────────
def status_bar(dark: bool = False) -> str:
    """Fausse barre d'état du téléphone (9:41, réseau, wifi, batterie)."""
    if not config.SHOW_STATUS_BAR:
        return '<div class="sb sb--off"></div>'
    tone = "sb--light" if dark else ""
    signal = svg_image(
        '<svg width="17" height="11" viewBox="0 0 17 11" fill="currentColor"><rect x="0" y="7" width="3" height="4" rx=".8"/>'
        '<rect x="4.7" y="5" width="3" height="6" rx=".8"/><rect x="9.4" y="2.5" width="3" height="8.5" rx=".8"/>'
        '<rect x="14" y="0" width="3" height="11" rx=".8" opacity=".35"/></svg>', 17, 11)
    wifi = svg_image(
        '<svg width="16" height="12" viewBox="0 0 16 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
        '<path d="M1.2 4.2a10 10 0 0 1 13.6 0"/><path d="M3.6 6.9a6.4 6.4 0 0 1 8.8 0"/>'
        '<circle cx="8" cy="10" r="1" fill="currentColor" stroke="none"/></svg>', 16, 12)
    battery = svg_image(
        '<svg width="25" height="12" viewBox="0 0 25 12" fill="none"><rect x=".6" y=".6" width="21" height="10.8" rx="3.2" stroke="currentColor" opacity=".45"/>'
        '<rect x="2" y="2" width="18" height="8" rx="2" fill="currentColor"/>'
        '<path d="M23 4v4c.8-.3 1.4-1 1.4-2s-.6-1.7-1.4-2z" fill="currentColor" opacity=".5"/></svg>', 25, 12)
    return (f'<div class="sb {tone}"><span class="sb__time">9:41</span>'
            f'<span class="sb__icons">{signal}{wifi}{battery}</span></div>')


def logo(variant: str = "glass") -> str:
    """Pastille « agriscan » (logo + nom)."""
    return (
        f'<span class="logo logo--{variant}"><span class="logo__mark">{icon("sprout", 16, 2.2)}</span>'
        f"<span>{config.APP_NAME}</span></span>"
    )


def round_btn(name: str, variant: str = "white", size: int = 18) -> str:
    return f'<span class="rbtn rbtn--{variant}">{icon(name, size, 2.1)}</span>'


def topbar(
    key: str,
    *,
    left: tuple[str, Callable, Sequence] | None = None,
    center: str = "",
    right: tuple[str, Callable, Sequence] | None = None,
    variant: str = "white",
    dark: bool = False,
    overlay: bool = False,
    left_html: str | None = None,
    right_html: str | None = None,
) -> None:
    """Barre supérieure : [bouton rond] [titre / logo] [bouton rond].

    `left` / `right` = (nom d'icône, callback, args). Les variantes HTML
    (`left_html`/`right_html`) permettent des éléments non cliquables.
    """
    cls = "topbar topbar--overlay" if overlay else "topbar"
    center_cls = "topbar__center topbar__center--title" if dark else "topbar__center"
    with st.container(key=f"topbar-{'ov-' if overlay else ''}{key}"):
        left_markup = left_html or (round_btn(left[0], variant) if left else '<span class="rbtn rbtn--none"></span>')
        right_markup = right_html or (round_btn(right[0], variant) if right else '<span class="rbtn rbtn--none"></span>')
        st.html(
            f'{status_bar(dark)}'
            f'<div class="{cls}">{left_markup}<div class="{center_cls}">{center}</div>{right_markup}</div>'
        )
        if left:
            st.button("Retour", key=f"btn-tbl-{key}", on_click=left[1], args=tuple(left[2]))
        if right:
            st.button("Action", key=f"btn-tbr-{key}", on_click=right[1], args=tuple(right[2]))


def cta(
    key: str,
    label: str,
    ic: str,
    on_click: Callable | None = None,
    args: Sequence = (),
    *,
    variant: str = "ink",
    floating: bool = False,
    thumb: str | None = None,
) -> None:
    """Bouton principal « pilule » : pastille ronde + libellé + chevrons »»»."""
    mark = f'<span class="cta__thumb" {bg(url=thumb)}></span>' if thumb else f'<span class="cta__icon">{icon(ic, 18, 2.2)}</span>'
    markup = f'<div class="cta cta--{variant}">{mark}<span class="cta__label">{escape(label)}</span>{chevrons()}</div>'
    # Le préfixe de clé « cta-float » déclenche le positionnement fixe en CSS
    prefix = "cta-float" if floating else "cta"
    clickable(markup, f"{prefix}-{key}", on_click, args, label=label)


def flat_button(
    key: str,
    label: str,
    ic: str | None = None,
    on_click: Callable | None = None,
    args: Sequence = (),
    *,
    variant: str = "white",
    extra_cls: str = "",
) -> None:
    """Bouton secondaire plat (icône + libellé centrés)."""
    glyph = icon(ic, 16, 2.1) if ic else ""
    markup = f'<div class="fbtn fbtn--{variant} {extra_cls}">{glyph}<span>{escape(label)}</span></div>'
    clickable(markup, f"fb-{key}", on_click, args, label=label)


def badge(text: str, tone: str = "amber", dot: bool = True, ic: str | None = None) -> str:
    lead = icon(ic, 12, 2.4) if ic else ('<i class="badge__dot"></i>' if dot else "")
    return f'<span class="badge badge--{tone}">{lead}{escape(text)}</span>'


def spacer(px: int) -> None:
    st.html(f'<div style="height:{px}px"></div>')


def toast(message: str, icon_emoji: str = "🌱") -> None:
    st.toast(message, icon=icon_emoji)


# ─────────────────────────── formulaires ───────────────────────────
def _svg_uri(name: str, color: str = "#a3a3a3", size: int = 18) -> str:
    return "data:image/svg+xml;utf8," + quote(icon_svg(name, size, 2, color), safe="")


def field_icon_css(key: str, ic: str, *, select: bool = False) -> None:
    """Place une icône à gauche d'un champ (via l'arrière-plan CSS, ciblé par clé)."""
    uri = _svg_uri(ic)
    target = f".st-key-{key} [data-baseweb=\"select\"]>div" if select else f".st-key-{key} input"
    st.markdown(
        f"<style>{target}{{background-image:url('{uri}')!important;background-repeat:no-repeat!important;"
        f"background-position:16px center!important;padding-left:44px!important;}}</style>",
        unsafe_allow_html=True,
    )


def text_field(
    key: str,
    label: str,
    ic: str,
    *,
    password: bool = False,
    placeholder: str = "",
    default: str | None = None,
) -> str:
    """Champ texte « pilule » avec libellé et icône (état dans `st.session_state[key]`)."""
    if default is not None and key not in st.session_state:
        st.session_state[key] = default
    field_icon_css(key, ic)
    return st.text_input(
        label, key=key, type="password" if password else "default",
        placeholder=placeholder,
    )


def password_strength(value: str) -> tuple[int, str]:
    """Score 0-4 et libellé de robustesse d'un mot de passe."""
    score = sum([
        len(value) >= 8,
        any(c.isdigit() for c in value) and any(c.isalpha() for c in value),
        any(c.isupper() for c in value) and any(c.islower() for c in value),
        any(not c.isalnum() for c in value) or len(value) >= 12,
    ])
    if not value:
        return 0, ""
    labels = {0: "Mot de passe faible", 1: "Mot de passe faible", 2: "Mot de passe moyen",
              3: "Mot de passe solide", 4: "Mot de passe très solide"}
    return score, labels[score]


# ─────────────────────────── photo & analyses ───────────────────────────
def photo_card(
    url: str,
    quality,
    *,
    zoom: float = 1.0,
    top_left: str = "",
    tools: bool = False,
    key: str = "photo",
) -> None:
    """Carte photo arrondie avec pastilles de qualité (netteté / lumière / cadrage)."""
    def tile(label: str, value: str) -> str:
        weak = "is-weak" if value == "Faible" else ""
        return f'<div class="metric {weak}"><small>{label}</small><b>{value}</b></div>'

    tools_html = ""
    if tools:
        tools_html = (f'<div class="photo-card__tools"><span>{icon("zoom-in", 14)}</span>'
                      f'<span>{icon("zoom-out", 14)}</span><span>{icon("crop", 14)}</span></div>')
    st.html(
        f'<div class="photo-card"><div class="photo-card__img" style="background-image:url(\'{url}\');'
        f'transform:scale({zoom})"></div>{top_left}{tools_html}'
        f'<div class="photo-card__metrics">{tile("Netteté", quality.sharpness)}'
        f'{tile("Lumière", quality.light)}{tile("Cadrage", quality.framing)}</div></div>'
    )


def analysis_row(a, *, key: str, on_click, args=()) -> None:
    """Ligne d'analyse (miniature + titre + maladie + badge + chevron)."""
    src = a.image_url
    tone = "amber" if a.status == "disease" else "green"
    markup = (
        f'<div class="arow"><span class="arow__img" style="background-image:url(\'{src}\')"></span>'
        f'<span class="arow__txt"><span class="arow__head"><b>{escape(a.plant)}</b><small>· {escape(a.when)}</small></span>'
        f'<span class="arow__sub">{escape(a.summary)}</span>{badge(a.badge, tone)}</span>'
        f'<span class="arow__go">{icon("chevron-right", 15)}</span></div>'
    )
    clickable(markup, f"arow-{key}", on_click, args, label=f"Ouvrir {a.plant}")


# ─────────────────────────── barre de navigation ───────────────────────────
NAV_ITEMS = [
    ("home", "Accueil", "home"),
    ("scan", "Scanner", "scan"),
    ("history", "Historique", "history"),
    ("profile", "Profil", "user"),
]


def bottom_nav(active: str, on_navigate: Callable[[str], None]) -> None:
    """Barre de navigation flottante à 4 onglets (fixée en bas de l'écran)."""
    with st.container(key="bottomnav"):
        for target, label, ic in NAV_ITEMS:
            state = "is-active" if target == active else ""
            markup = f'<div class="nav__item {state}"><span class="nav__ic">{icon(ic, 17, 2)}</span><span>{label}</span></div>'
            clickable(markup, f"nav-{target}", on_navigate, (target,), label=label)
