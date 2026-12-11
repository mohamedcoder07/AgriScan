"""Écran 17 – Historique des analyses (non présent dans le PDF : même langage visuel)."""
from __future__ import annotations

from .. import actions
from ..ui import components as ui
from ..ui import theme


def render() -> None:
    theme.set_background("#f2f2ef")
    ui.html(f'{ui.status_bar()}<div style="height:6px"></div>'
            '<h1 class="title-xl px">Historique</h1>'
            '<p class="subtitle px">Retrouvez toutes vos analyses de tomates.</p><div style="height:16px"></div>')
    for a in actions.all_analyses():
        ui.analysis_row(a, key=f"hist-{a.id}", on_click=actions.open_analysis, args=(a,))
        ui.spacer(8)
    ui.bottom_nav("history", actions.navigate_tab)
