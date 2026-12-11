"""Écran 7 – Autorisation d'accès à la caméra."""
from __future__ import annotations

from .. import actions, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon

_BENEFITS = [
    ("zap", "Analyse instantanée de vos feuilles de tomate"),
    ("shield", "Vos photos restent privées"),
    ("sliders", "Modifiable à tout moment dans Paramètres"),
]


def render() -> None:
    theme.set_background("#1a2511", pad_bottom=0)
    with ui.stack("bleed-permission"):
        ui.topbar(
            "permission", left=("x", state.back, ("home",)), variant="glass", dark=True, overlay=True,
            center=f'<span class="secure">{icon("lock", 11, 2.6)}Accès sécurisé</span>',
        )
        ui.html(
            f'<div class="perm-scan"><div class="scanframe scanframe--md"><i></i><i></i><i></i><i></i>'
            f'<b class="laser"></b><span class="perm-scan__cam">{icon("camera", 20, 2.2)}</span></div></div>'
        )
        with ui.stack("bleed-sheet-permission"):
            items = "".join(
                f'<div class="benefit"><span>{icon(ic, 14, 2.2)}</span>{text}</div>' for ic, text in _BENEFITS
            )
            ui.html('<h1 class="title-xl title-xl--sm">Autoriser l\'accès à la caméra</h1>'
                    '<p class="subtitle">Photographiez vos tomates pour identifier les maladies potentielles.</p>'
                    f'<div class="card card--list">{items}</div><div style="height:14px"></div>')
            ui.cta("allow", "Autoriser la caméra", "camera", actions.grant_camera)
            ui.spacer(10)
            ui.flat_button("import", "Importer une photo", "image", state.go, ("import",), variant="white")
            ui.spacer(24)
