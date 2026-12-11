"""Écran 1 – Bienvenue (onboarding visuel)."""
from __future__ import annotations

from .. import state
from ..ui import components as ui
from ..ui import theme
from ..ui.icons import icon


def _language_toast() -> None:
    ui.toast("Seul le français est disponible dans cette démonstration.", "🌐")


def render() -> None:
    theme.set_background("#1a2511", pad_bottom=0)
    with ui.stack("bleed-welcome"):
        ui.html(
            f"""
            {ui.status_bar(dark=True)}
            <div class="welcome">
              <div class="welcome__top">
                {ui.logo("glass")}
                <span class="lang">{icon("globe", 14, 2)}<span>Français</span></span>
              </div>
              <div class="welcome__scan">
                <div class="scanframe scanframe--lg"><i></i><i></i><i></i><i></i></div>
                <span class="ai-tag"><span class="ai-tag__mark">{icon("wand", 12, 2.2)}</span>Diagnostic par IA</span>
              </div>
              <div class="welcome__copy">
                <div class="dots"><i class="on"></i><i></i><i></i></div>
                <h1 class="title-xl title-xl--hero"><span class="muted">Des tomates</span><br>en meilleure santé</h1>
                <p class="welcome__text">Une photo suffit pour savoir si vos tomates sont malades ou saines,
                grâce à l'intelligence artificielle.</p>
              </div>
            </div>
            """
        )
        with ui.stack("welcome-actions"):
            ui.cta("start", "Commencer", "sprout", state.go, ("register",), variant="white")
            ui.spacer(10)
            ui.flat_button("have-account", "J'ai déjà un compte", None, state.go, ("login",), variant="glass")
        # Zone cliquable du sélecteur de langue (coin supérieur droit)
        ui.hotspot("lang", "right", _language_toast)
