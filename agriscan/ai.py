"""Convertit la réponse JSON du backend (Gemini) en objets affichables par les écrans."""
from . import data

# Partie de la plante photographiée → (libellé affiché, emoji)
PARTS = {"feuille": ("Feuille de tomate", "🍃"), "fruit": ("Fruit de tomate", "🍅"), "tige": ("Tige de tomate", "🌿")}
SEVERITY_LEVEL = {"Aucune": 0, "Faible": 1, "Modérée": 2, "Élevée": 3}

# Gemini ne choisit pas d'icônes : on les attribue dans l'ordre
SYMPTOM_ICONS = ["ring", "leaf", "sun", "droplet"]
FACTOR_ICONS = ["droplet", "wind", "rain"]
RECO_ICONS = ["scissors", "droplet", "wind", "shield"]


def to_diagnosis(result: dict, photo_url: str) -> data.Diagnosis:
    """Réponse de Gemini → `Diagnosis` (écrans Résultat, Détails, Recommandations)."""
    plant, emoji = PARTS.get(result.get("plant_part"), ("Plant de tomate", "🍅"))
    healthy = result.get("status") == "healthy"
    severity = result.get("severity")
    if severity not in SEVERITY_LEVEL or healthy:
        severity = "Aucune" if healthy else "Modérée"

    # .get() partout : Gemini peut omettre un champ, l'écran ne doit pas planter
    symptoms = [data.Symptom(SYMPTOM_ICONS[i % 4], s.get("label", ""), s.get("tone", "orange"))
                for i, s in enumerate(result.get("symptoms", [])[:4])]
    factors = [data.Factor(FACTOR_ICONS[i % 3], f) for i, f in enumerate(result.get("factors", [])[:3])]
    recommendations = [(RECO_ICONS[i % 4], r.get("title", "Conseil"), r.get("text", ""))
                       for i, r in enumerate(result.get("recommendations", [])[:4])]
    if not recommendations:
        recommendations = [("shield", "Faire confirmer le diagnostic",
                            "Consultez un technicien agricole avant tout traitement.")]

    return data.Diagnosis(
        key="gemini",
        name="Plant en bonne santé" if healthy else result.get("disease_name", "Anomalie détectée"),
        latin="Aucune anomalie détectée" if healthy else result.get("latin_name", "Agent non déterminé"),
        kind="Plant sain" if healthy else result.get("disease_type", "Maladie"),
        plant=plant,
        plant_emoji=emoji,
        status="healthy" if healthy else "disease",
        confidence=max(0, min(100, result.get("confidence", 0))),
        severity=severity,
        severity_level=SEVERITY_LEVEL[severity],
        summary=result.get("summary", "Analyse terminée."),
        about=result.get("about") or result.get("summary", ""),
        hero_image="leaf_scan",
        affected=[],
        symptoms=symptoms,
        factors=factors,
        recommendations=recommendations,
        hero_url=photo_url,
    )


def to_analysis(row: dict) -> data.Analysis:
    """Ligne de la table `analyses` (renvoyée par le backend) → ligne de l'historique."""
    diagnosis = to_diagnosis(row["result"], row["image"])
    healthy = row["status"] == "healthy"
    return data.Analysis(
        id=f"db{row['id']}",
        plant=diagnosis.plant,
        emoji=diagnosis.plant_emoji,
        when=row["created_at"][:16],
        status=row["status"],
        summary=row["disease"],
        badge="Aucun signe détecté" if healthy else "Maladie potentielle",
        confidence=row["confidence"],
        image_url=row["image"],
        diagnosis=diagnosis,
    )
