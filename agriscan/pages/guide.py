"""Écran 10 – Guide photo (« Réussir votre analyse »)."""
from __future__ import annotations

from .. import actions, data, services, state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _card(n: int, tip: dict) -> str:
    bad, good = services.image_url(tip["bad"]), services.image_url(tip["good"])
    return (
        f'<div class="tip-card"><div class="tip-card__head"><span class="num">{n}</span>'
        f'<span><b>{tip["title"]}</b><small>{tip["text"]}</small></span></div>'
        f'<div class="tip-card__pics"><div style="background-image:url(\'{bad}\')">'
        f'<span class="tag tag--bad">{icon("x", 10, 3)}À éviter</span></div>'
        f'<div style="background-image:url(\'{good}\')"><span class="tag tag--good">{icon("check", 10, 3)}Recommandé</span></div>'
        "</div></div>"
    )


def render() -> None:
    theme.set_background("#f7f6f2")
    ui.topbar("guide", left=("arrow-left", state.back, ("home",)), center="Guide photo",
              right_html=f'<span class="count-pill">{len(data.PHOTO_TIPS)} conseils</span>')
    ui.html('<h1 class="title-xl px" style="margin-top:14px">Réussir votre analyse</h1>'
            '<p class="subtitle px">Suivez ces conseils pour améliorer la qualité des résultats.</p>'
            '<div style="height:16px"></div>'
            + "".join(f'{_card(i, t)}<div style="height:10px"></div>' for i, t in enumerate(data.PHOTO_TIPS, 1)))
    ui.cta("take-photo", "Prendre une photo", "camera", actions.start_scan, floating=True)
