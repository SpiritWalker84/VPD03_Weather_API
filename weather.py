"""Получение текущей погоды для городов РФ через API Яндекс.Погоды."""
from weather_api_client import get_weather
from cities_ru import get_coordinates, get_available_cities
from weather_cache import save_cache, load_cache, get_cache_age_hours, CACHE_MAX_AGE_HOURS

# Коды состояний погоды API → текст на русском
CONDITION_RU = {
    "clear": "ясно",
    "partly-cloudy": "малооблачно",
    "cloudy": "облачно с прояснениями",
    "overcast": "пасмурно",
    "drizzle": "морось",
    "light-rain": "небольшой дождь",
    "rain": "дождь",
    "moderate-rain": "умеренный дождь",
    "heavy-rain": "сильный дождь",
    "showers": "ливень",
    "wet-snow": "дождь со снегом",
    "light-snow": "небольшой снег",
    "snow": "снег",
    "snow-showers": "снегопад",
    "hail": "град",
    "thunderstorm": "гроза",
    "thunderstorm-with-rain": "дождь с грозой",
    "thunderstorm-with-hail": "гроза с градом",
}


def _fact_to_display(city: str, fact: dict) -> dict:
    """Собирает словарь для отображения из fact и названия города."""
    condition_code = fact.get("condition", "")
    condition_ru = CONDITION_RU.get(condition_code, condition_code or "—")
    return {
        "city": city,
        "temp": fact.get("temp", "—"),
        "feels_like": fact.get("feels_like", "—"),
        "condition": condition_code,
        "condition_ru": condition_ru,
        "humidity": fact.get("humidity"),
        "pressure_mm": fact.get("pressure_mm"),
        "wind_speed": fact.get("wind_speed"),
    }


def get_weather_for_city(city_name: str) -> dict:
    """
    Получает текущую погоду для города РФ. Успешный ответ сохраняется в кэш.

    Args:
        city_name: Название города

    Returns:
        dict с ключами: city, temp, feels_like, condition_ru, humidity, pressure_mm, wind_speed

    Raises:
        Exception: Если город не найден или ошибка API
    """
    coords = get_coordinates(city_name)
    if not coords:
        raise ValueError(f"Город «{city_name}» не найден. Выберите город из списка.")

    lat, lon = coords
    data = get_weather(lat, lon)
    save_cache(city_name.strip(), lat, lon, data)

    fact = data.get("fact", {})
    return _fact_to_display(city_name.strip(), fact)


def get_cached_weather_display(max_age_hours: float = CACHE_MAX_AGE_HOURS) -> dict | None:
    """
    Возвращает данные для отображения из кэша, если кэш есть и младше max_age_hours.
    Иначе None. В возвращаемом dict добавлены ключи cached_at (ISO строка) и from_cache=True.
    """
    cache = load_cache()
    if not cache or "data" not in cache or "fetched_at" not in cache:
        return None
    age_hours = get_cache_age_hours()
    if age_hours is None or age_hours >= max_age_hours:
        return None
    fact = cache["data"].get("fact", {})
    city = cache.get("city", "—")
    out = _fact_to_display(city, fact)
    out["from_cache"] = True
    out["cached_at"] = cache["fetched_at"]
    return out
