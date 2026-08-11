import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "dbname": os.getenv("DB_NAME", "air_traffic"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD"),
}

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENS_KY_STATES_URL = "https://opensky-network.org/api/states/all"

COUNTRIES_LIST = [
    "United States",
    "Russia",
    "China",
    "India",
    "Brazil",
    "Canada",
    "Australia",
    "Germany",
    "France",
    "Japan",
]
