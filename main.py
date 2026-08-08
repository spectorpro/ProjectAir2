from src.config import COUNTRIES_LIST
from src.api_client import get_country_bbox, fetch_all_states
from src.db_manager import DBManager

def load_countries(db: DBManager) -> Dict[str, int]:
    """
    Загружает страны и возвращает mapping {country_name: id} для последующего JOIN.
    """
    countries_data = []
    for name in COUNTRIES_LIST:
        bbox = get_country_bbox(name)
        if bbox:
            countries_data.append({
                "name": name,
                **bbox,
            })

    db.insert_countries(countries_data)

    # Получаем id стран для маппинга
    query = "SELECT id, name FROM countries;"
    rows = db._execute_query(query)
    return {row["name"]: row["id"] for row in rows}

def filter_planes_by_country(planes, country_bboxes: Dict[str, Dict]) -> List[Dict]:
    """
    Фильтрует самолеты, оставляя только те, что находятся в границах указанных стран.
    Это упрощенная логика: проверяем, попадает ли lat/lon в bbox страны.
    Для курсовой достаточно такой фильтрации.
    """
    filtered = []
    for p in planes:
        lat = p.get("latitude")
        lon = p.get("longitude")
        if lat is None or lon is None:
            continue
        for country, bbox in country_bboxes.items():
            if (bbox["min_lat"] <= lat <= bbox["max_lat"] and
                bbox["min_lon"] <= lon <= bbox["max_lon"]):
                p["country_name"] = country
                filtered.append(p)
                break
    return filtered

def main():
    db = DBManager()

    # 1. Загрузка стран
    country_bboxes = {}
    for name in COUNTRIES_LIST:
        bbox = get_country_bbox(name)
        if bbox:
            country_bboxes[name] = bbox

    country_mapping = load_countries(db)

    # 2. Получение всех самолетов из Opensky
    all_planes = fetch_all_states()

    # 3. Фильтрация: оставляем только самолеты над выбранными странами
    planes_in_countries = filter_planes_by_country(all_planes, country_bboxes)

    # 4. Загрузка самолетов
    db.insert_aeroplanes(planes_in_countries, country_mapping)

    # 5. Демонстрация методов
    print("Страны и кол-во самолетов:")
    for row in db.get_countries_and_aeroplanes_count():
        print(row)

    print("\nСредняя скорость:", db.get_avg_speed())

    print("\nСамолеты быстрее средней скорости (первые 10):")
    for row in db.get_aeroplanes_with_higher_speed()[:10]:
        print(row["callsign"], row["velocity"])

    print("\nСамолеты с позывным, содержащим 'ACA':")
    for row in db.get_aeroplanes_with_keyword("ACA"):
        print(row["callsign"])

    db.close()

if __name__ == "__main__":
    main()
