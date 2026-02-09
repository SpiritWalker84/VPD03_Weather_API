"""Кэш последнего успешного ответа API погоды."""
import json
from datetime import datetime, timezone
from pathlib import Path

CACHE_FILE = Path(__file__).parent / "weather_cache.json"
CACHE_MAX_AGE_HOURS = 3


def save_cache(city: str, lat: float, lon: float, data: dict) -> None:
    """Сохраняет ответ API в кэш с метаданными city, lat, lon, fetched_at."""
    payload = {
        "city": city,
        "lat": lat,
        "lon": lon,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def load_cache() -> dict | None:
    """Читает кэш из файла. Возвращает None при отсутствии или ошибке."""
    if not CACHE_FILE.exists():
        return None
    try:
        with open(CACHE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def get_cache_age_hours() -> float | None:
    """Возвращает возраст кэша в часах или None, если кэша нет или он невалиден."""
    cache = load_cache()
    if not cache or "fetched_at" not in cache:
        return None
    try:
        fetched = datetime.fromisoformat(cache["fetched_at"].replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - fetched
        return delta.total_seconds() / 3600
    except (ValueError, TypeError):
        return None


def is_cache_fresh(max_age_hours: float = CACHE_MAX_AGE_HOURS) -> bool:
    """Проверяет, есть ли кэш и не старше max_age_hours часов."""
    age = get_cache_age_hours()
    return age is not None and age < max_age_hours
