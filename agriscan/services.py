"""Photos : création depuis la caméra/un fichier et contrôle qualité (netteté, luminosité).

Le contrôle est réel (Pillow + NumPy). Le diagnostic, lui, est fait par le backend (Gemini).
"""
from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache

import numpy as np
from PIL import Image, ImageOps

from .config import IMAGES_DIR, IMAGES_URL

# Seuils empiriques (variance du laplacien / luminosité moyenne 0-255)
SHARP_HIGH = 120.0
SHARP_LOW = 35.0
LIGHT_LOW = 55.0
LIGHT_HIGH = 215.0


@dataclass(frozen=True)
class Quality:
    sharpness: str  # Élevée | Moyenne | Faible
    light: str  # Bonne | Moyenne | Faible
    framing: str  # Centré | Correct
    ok: bool


@dataclass(frozen=True)
class Photo:
    source: str  # "camera" | "gallery" | "upload"
    name: str | None  # nom d'une image statique
    data_uri: str | None  # image importée par l'utilisateur
    taken_at: str
    quality: Quality

    @property
    def url(self) -> str:
        return self.data_uri or image_url(self.name or "leaf_scan")


def image_url(name: str) -> str:
    return f"{IMAGES_URL}/{name}.jpg"


def _laplacian_variance(gray: np.ndarray) -> float:
    lap = (-4 * gray[1:-1, 1:-1] + gray[:-2, 1:-1] + gray[2:, 1:-1]
           + gray[1:-1, :-2] + gray[1:-1, 2:])
    return float(lap.var())


def assess_quality(image: Image.Image) -> Quality:
    """Évalue netteté, luminosité et cadrage d'une image."""
    gray_img = ImageOps.grayscale(ImageOps.exif_transpose(image))
    gray_img.thumbnail((480, 480))
    gray = np.asarray(gray_img, dtype=np.float32)
    sharp = _laplacian_variance(gray)
    mean = float(gray.mean())

    sharpness = "Élevée" if sharp >= SHARP_HIGH else "Moyenne" if sharp >= SHARP_LOW else "Faible"
    light = "Bonne" if LIGHT_LOW <= mean <= LIGHT_HIGH else "Faible"
    if light == "Bonne" and sharpness == "Faible":
        light = "Moyenne"
    # Cadrage : l'image doit avoir un sujet suffisamment contrasté au centre
    h, w = gray.shape
    centre = gray[h // 4: 3 * h // 4, w // 4: 3 * w // 4]
    framing = "Centré" if centre.std() >= gray.std() * 0.8 else "Correct"
    return Quality(sharpness, light, framing, ok=sharpness != "Faible" and light != "Faible")


@lru_cache(maxsize=32)
def quality_of_static(name: str) -> Quality:
    with Image.open(IMAGES_DIR / f"{name}.jpg") as img:
        return assess_quality(img)


def _timestamp() -> str:
    return datetime.now().strftime("%H:%M")


def photo_from_static(name: str, source: str = "gallery") -> Photo:
    """Photo d'exemple issue des ressources de l'application (galerie de démonstration)."""
    return Photo(source, name, None, _timestamp(), quality_of_static(name))


def photo_from_upload(raw: bytes, source: str = "upload") -> Photo:
    """Photo réelle (fichier importé ou prise de vue de la caméra du navigateur)."""
    with Image.open(io.BytesIO(raw)) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        quality = assess_quality(img)
        img.thumbnail((1000, 1000))
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=85)
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return Photo(source, None, uri, _timestamp(), quality)


def photo_bytes(photo: Photo) -> bytes:
    """Octets JPEG de la photo (importée ou d'exemple)."""
    if photo.data_uri:
        return base64.b64decode(photo.data_uri.split(",", 1)[1])
    return (IMAGES_DIR / f"{photo.name}.jpg").read_bytes()


def photo_data_uri(photo: Photo) -> str:
    """Photo sous forme de data URI (c'est ce format qui est stocké en base)."""
    return photo.data_uri or "data:image/jpeg;base64," + base64.b64encode(photo_bytes(photo)).decode()
