DB_URL = "sqlite+aiosqlite:///./items.db"

NATS_URL = "nats://127.0.0.1:4222"
NATS_SUBJECT = "items.updates"

INTERVAL_SECONDS = 600

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


DEFAULT_CITIES = [
    {"city": "Moscow",            "lat": 55.7558, "lon": 37.6173},
    {"city": "Saint Petersburg",  "lat": 59.9311, "lon": 30.3609},
    {"city": "Novosibirsk",       "lat": 55.0084, "lon": 82.9357},
    {"city": "Yekaterinburg",     "lat": 56.8389, "lon": 60.6057},
    {"city": "Kazan",             "lat": 55.7961, "lon": 49.1064},
    {"city": "Nizhny Novgorod",   "lat": 56.2965, "lon": 43.9361},
    {"city": "Chelyabinsk",       "lat": 55.1644, "lon": 61.4368},
    {"city": "Samara",            "lat": 53.1959, "lon": 50.1008},
    {"city": "Omsk",              "lat": 54.9885, "lon": 73.3242},
    {"city": "Rostov-on-Don",     "lat": 47.2357, "lon": 39.7015},
    {"city": "Izhevsk",           "lat": 56.8526, "lon": 53.2045},
]
