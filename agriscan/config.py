"""Constantes globales : chemins, palette et options d'affichage."""
from __future__ import annotations

import os
from pathlib import Path

# Adresse du backend FastAPI (uvicorn backend.main:app)
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = Path(__file__).resolve().parent / "styles"
STATIC_DIR = ROOT / "static"
IMAGES_DIR = STATIC_DIR / "images"

# URL publique des images (Streamlit sert ./static sous /app/static/)
IMAGES_URL = "/app/static/images"

APP_NAME = "agriscan"
APP_TITLE = "AgriScan"

# Affiche la fausse barre d'état « 9:41 » présente dans la maquette
SHOW_STATUS_BAR = True

