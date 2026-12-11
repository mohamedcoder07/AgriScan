"""Client HTTP : l'application Streamlit parle au backend FastAPI via ces fonctions."""
import requests

from .config import API_URL


class ApiError(Exception):
    """Erreur avec un message directement affichable à l'utilisateur."""


def _call(method: str, path: str, timeout: float = 100, **kwargs):
    try:
        resp = requests.request(method, API_URL + path, timeout=timeout, **kwargs)
    except requests.RequestException:
        raise ApiError("Backend injoignable : lancez « uvicorn backend.main:app --reload ».")
    if resp.status_code >= 400:  # le backend met le message d'erreur dans "detail"
        try:
            message = resp.json()["detail"]
        except (ValueError, KeyError):
            message = f"Erreur du serveur ({resp.status_code})."
        raise ApiError(message if isinstance(message, str) else "Données invalides.")
    return resp.json()


def health() -> dict | None:
    """État du backend, ou None s'il est arrêté."""
    try:
        return _call("GET", "/health", timeout=1.5)
    except ApiError:
        return None


def register(full_name: str, email: str, password: str) -> dict:
    return _call("POST", "/register", json={"full_name": full_name, "email": email, "password": password})


def login(email: str, password: str) -> dict:
    return _call("POST", "/login", json={"email": email, "password": password})


def analyze(image: bytes) -> dict:
    """Envoie la photo au backend, qui interroge Gemini."""
    return _call("POST", "/analyze", files={"image": ("photo.jpg", image, "image/jpeg")})


def save_analysis(user_id: int, result: dict, image: str) -> dict:
    return _call("POST", "/analyses", json={"user_id": user_id, "result": result, "image": image})


def list_analyses(user_id: int) -> list[dict]:
    return _call("GET", "/analyses", params={"user_id": user_id})


def database() -> dict:
    return _call("GET", "/database", timeout=3)
