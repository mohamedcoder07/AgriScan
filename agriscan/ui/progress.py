"""HTML du panneau de progression de l'écran « Analyse en cours » (barre + 4 étapes)."""
from .. import data
from .icons import icon

_TICKS = 36
_HEIGHTS = [10, 14, 8, 16, 12, 18, 9, 15]


def _ticks(pct: int) -> str:
    """Barre de progression faite de petits traits verticaux."""
    filled = round(pct / 100 * _TICKS)
    bars = [f'<i class="{"on" if i < filled else ""}" style="height:{_HEIGHTS[i % 8]}px"></i>'
            for i in range(_TICKS)]
    return f'<div class="ticks">{"".join(bars)}</div>'


def _step(i: int, label: str, done: int) -> str:
    """Une étape : terminée, en cours ou en attente."""
    if i < done:
        return (f'<div class="step step--done"><span class="step__dot">{icon("check", 12, 3)}</span>'
                f'<b>{label}</b><em>Terminé</em></div>')
    if i == done:
        return f'<div class="step step--now"><span class="step__dot"><u></u></span><b>{label}</b><em>En cours</em></div>'
    return f'<div class="step"><span class="step__dot">{i + 1}</span><b>{label}</b><em>En attente</em></div>'


def panel(pct: int, done: int) -> str:
    """Panneau complet : `pct` = pourcentage, `done` = nombre d'étapes terminées."""
    steps = "".join(_step(i, label, done) for i, label in enumerate(data.ANALYSIS_STEPS))
    return (
        f'<div class="progress"><div class="progress__head"><span><small>Progression</small>'
        f'<b>Étape {min(done + 1, 4)} sur 4</b></span><span class="progress__pct">{pct}<i>%</i></span></div>'
        f'{_ticks(pct)}<div class="steps-list">{steps}</div></div>'
        f'<p class="wait">{icon("clock", 13, 2)}Cela ne prendra que quelques instants.</p>'
    )
