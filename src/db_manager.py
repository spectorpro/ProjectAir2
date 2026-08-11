import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any
from src.config import DB_CONFIG

class DBManager:
    """
    Класс для управления подключением к PostgreSQL и выполнения запросов.
    Все методы возвращают данные в виде списков словарей (RealDictCursor).
    """

    def __init__(self):
        self.conn = psycopg2.connect(**DB_CONFIG)

    def close(self):
        if self.conn:
            self.conn.close()

    def _execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Вспомогательный метод для выполнения SELECT-запросов.
        Возвращает список словарей.
        """
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            return cur.fetchall()

    def insert_countries(self, countries_data: List[Dict[str, Any]]) -> None:
        """
        Вставляет данные о странах в таблицу countries.
        countries_data: список dict с ключами name, min_lat, max_lat, min_lon, max_lon
        """
        query = """
            INSERT INTO countries (name, min_lat, max_lat, min_lon, max_lon)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (name) DO NOTHING;
        """
        with self.conn.cursor() as cur:
            for c in countries_data:
                cur.execute(query, (
                    c["name"],
                    c["min_lat"],
                    c["max_lat"],
                    c["min_lon"],
                    c["max_lon"],
                ))
            self.conn.commit()

    def insert_aeroplanes(self, planes_data: List[Dict[str, Any]], country_mapping: Dict[str, int]) -> None:
        """
        Вставляет самолеты в таблицу aeroplanes.
        country_mapping: dict {country_name: country_id} для JOIN по стране.
        """
        query = """
            INSERT INTO aeroplanes (
                icao24, callsign, origin_country, time_position, last_contact,
                longitude, latitude, baro_altitude, velocity, true_track,
                vertical_rate, country_id
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s
            )
            ON CONFLICT (icao24) DO UPDATE SET
                callsign = EXCLUDED.callsign,
                origin_country = EXCLUDED.origin_country,
                time_position = EXCLUDED.time_position,
                last_contact = EXCLUDED.last_contact,
                longitude = EXCLUDED.longitude,
                latitude = EXCLUDED.latitude,
                baro_altitude = EXCLUDED.baro_altitude,
                velocity = EXCLUDED.velocity,
                true_track = EXCLUDED.true_track,
                vertical_rate = EXCLUDED.vertical_rate,
                country_id = EXCLUDED.country_id;
        """
        with self.conn.cursor() as cur:
            for plane in planes_data:
                country_name = plane.get("origin_country")
                country_id = country_mapping.get(country_name)
                cur.execute(query, (
                    plane["icao24"],
                    plane["callsign"],
                    country_name,
                    plane.get("time_position"),
                    plane.get("last_contact"),
                    plane.get("longitude"),
                    plane.get("latitude"),
                    plane.get("baro_altitude"),
                    plane.get("velocity"),
                    plane.get("true_track"),
                    plane.get("vertical_rate"),
                    country_id,
                ))
            self.conn.commit()

    def get_countries_and_aeroplanes_count(self) -> List[Dict[str, Any]]:
        """
        Возвращает список всех стран и количество самолетов в их воздушных пространствах.
        Использует JOIN countries и aeroplanes.
        """
        query = """
            SELECT c.name AS country_name, COUNT(a.icao24) AS planes_count
            FROM countries c
            LEFT JOIN aeroplanes a ON c.id = a.country_id
            GROUP BY c.id, c.name
            ORDER BY planes_count DESC;
        """
        return self._execute_query(query)

    def get_all_aeroplanes(self) -> List[Dict[str, Any]]:
        """
        Возвращает полный список всех воздушных судов.
        """
        query = "SELECT * FROM aeroplanes;"
        return self._execute_query(query)

    def get_avg_speed(self) -> float:
        """
        Возвращает среднюю скорость по всем самолетам.
        Если нет данных — возвращает 0.0.
        """
        query = "SELECT COALESCE(AVG(velocity), 0) AS avg_speed FROM aeroplanes;"
        result = self._execute_query(query)
        return float(result[0]["avg_speed"]) if result else 0.0

    def get_aeroplanes_with_higher_speed(self) -> List[Dict[str, Any]]:
        """
        Возвращает все самолеты, у которых скорость выше средней.
        """
        avg_speed = self.get_avg_speed()
        query = """
            SELECT * FROM aeroplanes
            WHERE velocity > %s;
        """
        return self._execute_query(query, (avg_speed,))

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Возвращает самолеты, в позывном которых содержится переданная подстрока.
        Поиск регистронезависимый.
        """
        query = """
            SELECT * FROM aeroplanes
            WHERE callsign ILIKE %s;
        """
        pattern = f"%{keyword}%"
        return self._execute_query(query, (pattern,))
