"""Модуль для работы с API погоды Яндекс."""
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

YANDEX_WEATHER_URL = "https://api.weather.yandex.ru/v2/forecast"
HEADER_KEY = "X-Yandex-Weather-Key"
MAX_RETRIES = 3
RETRY_DELAYS = (1, 2, 4)  # секунды между попытками


def get_weather(lat: float, lon: float) -> dict:
    """
    Получает текущую погоду и прогноз по координатам.
    При 429 или временных сетевых ошибках — до 3 попыток с паузами 1s, 2s, 4s.

    Args:
        lat: Широта
        lon: Долгота

    Returns:
        dict: Данные ответа API (ключ 'fact' — текущая погода)

    Raises:
        Exception: При отсутствии ключа, ошибках сети или API
    """
    access_key = os.getenv("YANDEX_WEATHER_KEY")
    if not access_key or not access_key.strip():
        raise Exception("Не задан YANDEX_WEATHER_KEY в .env")

    headers = {HEADER_KEY: access_key.strip()}
    params = {"lat": lat, "lon": lon}
    last_error = None

    for attempt in range(MAX_RETRIES):
        if attempt > 0:
            delay = RETRY_DELAYS[attempt - 1]
            time.sleep(delay)

        try:
            response = requests.get(
                YANDEX_WEATHER_URL, headers=headers, params=params, timeout=15
            )
        except requests.exceptions.SSLError as e:
            raise Exception(
                f"Ошибка SSL при подключении к API. Возможно, проблема с сертификатами или прокси.\nПодробнее: {e}"
            ) from e
        except (
            requests.exceptions.ConnectTimeout,
            requests.exceptions.ConnectionError,
            requests.exceptions.ReadTimeout,
        ) as e:
            last_error = e
            if attempt == MAX_RETRIES - 1:
                raise Exception(
                    f"Не удалось подключиться к API после {MAX_RETRIES} попыток. "
                    f"Проверьте интернет, VPN и файрвол.\nПодробнее: {e}"
                ) from e
            continue
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка сети: не удалось подключиться к API.\nПодробнее: {e}") from e

        if response.status_code == 429:
            last_error = Exception(f"HTTP 429 (лимит запросов)")
            if attempt == MAX_RETRIES - 1:
                raise Exception(
                    f"Превышен лимит запросов к API (429). Попробуйте позже."
                ) from last_error
            continue

        if response.status_code == 403:
            raise Exception("Доступ запрещён. Проверьте ключ YANDEX_WEATHER_KEY в .env")
        if response.status_code == 404:
            raise Exception("Координаты не поддерживаются API")
        if response.status_code >= 500:
            last_error = Exception(f"HTTP {response.status_code}")
            if attempt == MAX_RETRIES - 1:
                raise Exception(
                    f"Ошибка сервера API после {MAX_RETRIES} попыток: HTTP {response.status_code}"
                ) from last_error
            continue
        if response.status_code != 200:
            raise Exception(f"Ошибка API: HTTP {response.status_code}")

        try:
            data = response.json()
        except ValueError:
            raise Exception("Некорректный ответ от сервера")

        if "fact" not in data:
            raise Exception("В ответе API нет данных о текущей погоде (fact)")

        return data

    raise Exception("Не удалось получить данные от API.") from last_error
