import requests
from typing import List, Dict, Any, Optional
from src.config import NOMINATIM_URL, OPENS_KY_STATES_URL, COUNTRIES_LIST


def get_country_bbox(country_name: str) -> Optional[Dict[str, float]]:
    """
    Получает bounding box (min_lat, max_lat, min_lon, max_lon) для страны
    через Nominatim API.

    Returns:
        dict с ключами min_lat, max_lat, min_lon, max_lon или None, если не найдено.
    """
    params = {
        "format": "json",
        "q": country_name,
        "addressdetails": 1,
        "limit": 1,
    }
    headers = {"User-Agent": "CourseProject/1.0"}
    resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if not data:
        return None

    bbox = data[0].get("boundingbox")
    if not bbox:
        return None

    # Nominatim возвращает [min_lat, max_lat, min_lon, max_lon]
    return {
        "min_lat": float(bbox[0]),
        "max_lat": float(bbox[1]),
        "min_lon": float(bbox[2]),
        "max_lon": float(bbox[3]),
    }


def fetch_all_states() -> List[Dict[str, Any]]:
    """
    Запрашивает все состояния самолетов через Opensky API.
    Возвращает список словарей с данными о каждом самолете.
    """
    resp = requests.get(OPENS_KY_STATES_URL, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    states = data.get("states", [])
    # states — список списков; преобразуем в список словарей для удобства
    fields = [
        "icao24", "callsign", "origin_country", "time_position", "last_contact",
        "longitude", "latitude", "baro_altitude", "on_ground", "velocity",
        "true_track", "vertical_rate", "sensors", "geo_altitude", "squawk",
        "spi", "position_source"
    ]
    result = []
    for state in states:
        row = dict(zip(fields, state))
        result.append(row)
    return result
