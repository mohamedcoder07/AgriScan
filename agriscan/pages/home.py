"""Écran 6 – Accueil.

Deux variantes présentes dans le PDF :
  * v2 (frame p.8, par défaut) : stats, carte sombre, alerte, carrousel ;
  * v1 (frame p.2) : carte blanche, liste d'analyses, astuce.
"""
from __future__ import annotations

import streamlit as st

from .. import actions, data, state
from ..services import image_url
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon

_USER = data.USER


def _toast(message: str, emoji: str) -> None:
    ui.toast(message, emoji)


def _greeting() -> str:
    return (f'<h1 class="greet">Bonjour,<br>{_USER["first_name"]} 👋</h1>'
            '<p class="greet-sub">Comment vont vos tomates aujourd\'hui ?</p>')


def _avatar() -> str:
    return f'<span class="avatar" style="background-image:url(\'{image_url(_USER["avatar"])}\')"></span>'


def _bell() -> str:
    return f'<span class="rbtn rbtn--glass rbtn--bell">{icon("bell", 17, 2)}<i class="notif"></i></span>'


# ─────────────────────────── variante v2 (frame p.8) ───────────────────────────
def _stats_html() -> str:
    """Les 3 chiffres du haut de l'accueil, calculés sur les analyses de la base de données."""
    rows = actions.all_analyses()
    sick = sum(a.status == "disease" for a in rows)
    stats = [
        ("Analyses", len(rows), "Au total", "neutral", ""),
        ("Sans signe", len(rows) - sick, "Saines", "good", icon("leaf", 13, 2.4)),
        ("Alertes", sick, "À surveiller", "warn", icon("alert", 13, 2.4)),
    ]
    tiles = [f'<div class="stat stat--{tone}"><small>{label}</small><b>{value}{extra}</b><span>{caption}</span></div>'
             for label, value, caption, tone, extra in stats]
    return f'<div class="stats">{"".join(tiles)}</div>'


def _render_v2() -> None:
    with ui.stack("bleed-home"):
        ui.html(
            f'<div class="home-hero home-hero--v2 full">{ui.status_bar(dark=True)}'
            f'<div class="home-hero__top">{ui.logo("glass")}<span class="home-hero__tools">{_bell()}{_avatar()}</span></div>'
            f'<span class="weather">{icon("cloud-sun", 14, 2)}<span>{data.WEATHER["temp"]} · {data.WEATHER["label"]}'
            f' · Humidité {data.WEATHER["humidity"]}</span></span>'
            f'{_greeting()}{_stats_html()}</div>'
        )
        ui.hotspot("bell", "right", _toast, ("Aucune nouvelle notification.", "🔔"), label="Notifications")
        ui.hotspot("avatar", "right", state.go, ("profile",), label="Profil")

    with ui.stack("home-scan-dark"):
        ui.html(
            '<div class="scan-img" style="background-image:url(\'/app/static/images/leaf_scan.jpg\')">'
            '<span class="ai-tag ai-tag--sm"><i></i>Détection par IA</span>'
            '<div class="scanframe scanframe--xs"><i></i><i></i><i></i><i></i></div>'
            '<div class="scan-img__copy"><h3>Analysez vos tomates</h3>'
            '<p>Prenez une photo pour savoir si votre tomate est malade.</p></div></div>'
        )
        ui.spacer(8)
        ui.cta("scan-v2", "Scanner une tomate", "camera", actions.start_scan, variant="white")
        ui.spacer(8)
        ui.flat_button("import-v2", "Importer une photo", "image", state.go, ("import",), variant="glass")

    ui.clickable(
        f'<div class="alert-card"><span class="alert-card__ic">{icon("droplet", 17, 2.2)}</span>'
        '<span class="alert-card__txt"><b>Risque de septoriose cette semaine</b>'
        '<small>Humidité élevée jusqu\'à jeudi. Inspectez vos tomates.</small></span>'
        f'<span class="alert-card__go">{icon("chevron-right", 15, 2.2)}</span></div>',
        "risk-alert", _open_first_disease, label="Risque de septoriose",
    )

    _section_header("Analyses récentes", "history")
    with st.container(key="carousel", horizontal=True, wrap=False, gap="small"):
        for a in actions.all_analyses()[:6]:
            src = a.image_url
            badge_cls = "badge--white" if a.status == "disease" else "badge--white badge--ok"
            ui.clickable(
                f'<div class="rcard"><div class="rcard__img" style="background-image:url(\'{src}\')">'
                f'<span class="badge {badge_cls}"><i class="badge__dot"></i>{a.badge}</span>'
                f'{f"<span class=pct>{a.confidence} %</span>" if a.status == "disease" else ""}</div>'
                f'<div class="rcard__body"><span><b>{a.plant}</b><small>{a.summary if a.status == "disease" else "Bonne santé"}'
                f' · {a.when}</small></span><span class="arow__go">{icon("chevron-right", 14, 2.2)}</span></div></div>',
                f"rcard-{a.id}", actions.open_analysis, (a,), label=f"Ouvrir {a.plant}",
            )

    ui.html('<h2 class="section-title px" style="margin:26px 0 12px">Conseil du jour</h2>')
    ui.clickable(
        f'<div class="tip-photo" style="background-image:url(\'/app/static/images/hand_leaf.jpg\')">'
        f'<div class="tip-photo__box"><span class="tip-photo__ic">{icon("wand", 16, 2.2)}</span>'
        f'<span>{data.DAILY_TIP}</span></div></div>',
        "tip-v2", state.go, ("guide",), label="Conseil du jour",
    )


# ─────────────────────────── variante v1 (frame p.2) ───────────────────────────
def _render_v1() -> None:
    with ui.stack("bleed-home"):
        ui.html(
            f'<div class="home-hero home-hero--v1 full">{ui.status_bar(dark=True)}'
            f'<div class="home-hero__top"><span class="rbtn rbtn--glass">{icon("menu", 17, 2.2)}</span>'
            f'<span class="weather weather--inline">{icon("cloud-sun", 14, 2)}'
            f'<span>{data.WEATHER["temp"]} · {data.WEATHER["label"]}</span></span>'
            f'<span class="home-hero__tools">{_bell()}{_avatar()}</span></div>{_greeting()}</div>'
        )
        ui.hotspot("menu", "left", _toast, ("Menu non disponible dans la démo.", "☰"), label="Menu")
        ui.hotspot("bell", "right", _toast, ("Aucune nouvelle notification.", "🔔"), label="Notifications")
        ui.hotspot("avatar", "right", state.go, ("profile",), label="Profil")

    with ui.stack("home-scan-card"):
        ui.html(
            '<div class="scan-img scan-img--light" style="background-image:url(\'/app/static/images/leaf_scan.jpg\')">'
            '<span class="ai-tag ai-tag--sm"><i></i>Détection par IA</span>'
            '<div class="scanframe scanframe--xs"><i></i><i></i><i></i><i></i></div></div>'
            '<h3 class="card-title">Analysez vos tomates</h3>'
            '<p class="card-text">Prenez une photo pour savoir si votre tomate est malade.</p>'
        )
        ui.cta("scan-v1", "Scanner une tomate", "camera", actions.start_scan)
        ui.spacer(8)
        ui.flat_button("import-v1", "Importer une photo", "image", state.go, ("import",), variant="soft")

    _section_header("Analyses récentes", "history")
    for a in actions.all_analyses()[:2]:
        ui.analysis_row(a, key=f"home-{a.id}", on_click=actions.open_analysis, args=(a,))
        ui.spacer(8)

    ui.html('<h2 class="section-title px" style="margin:22px 0 12px">Conseil du jour</h2>')
    ui.clickable(
        f'<div class="tip-dark"><span class="tip-dark__txt"><small>{icon("wand", 12, 2.4)}Astuce AgriScan</small>'
        f'<b>{data.DAILY_TIP}</b></span>'
        '<span class="tip-dark__img" style="background-image:url(\'/app/static/images/hand_leaf.jpg\')"></span></div>',
        "tip-v1", state.go, ("guide",), label="Conseil du jour",
    )


# ─────────────────────────── commun ───────────────────────────
def _section_header(title: str, target: str) -> None:
    with st.container(key="sec-head", horizontal=True, vertical_alignment="center"):
        ui.html(f'<h2 class="section-title px">{title}</h2>')
        ui.clickable(f'<span class="chip-link">Tout voir{icon("chevron-right", 12, 2.4)}</span>',
                     f"see-all-{title[:4]}", state.go, (target,), label="Tout voir")


def _open_first_disease() -> None:
    first = next((a for a in actions.all_analyses() if a.status == "disease"), None)
    if first:
        actions.open_analysis(first)


def render() -> None:
    theme.set_background("#f2f2ef")
    if st.session_state.home_variant == "v1":
        _render_v1()
    else:
        _render_v2()
    ui.bottom_nav("home", actions.navigate_tab)
