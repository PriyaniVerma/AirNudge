"""Gets the outdoor reading and converts it to India's AQI scale."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import time
import requests

# For each city: the words to search on aqicn, its main page (if any), and a box on
# the map (lowest and highest latitude, lowest and highest longitude) to stay inside.
CITIES = {
    "delhi": {"search": ["delhi"], "main": "delhi", "box": (28.40, 28.90, 76.80, 77.40)},
    "mohali": {"search": ["mohali", "chandigarh"], "main": None, "box": (30.55, 30.85, 76.60, 76.95)},
}
MOST_STATIONS = 12      # how many of the most recently updated stations to read
FRESH_HOURS = 2         # only readings newer than this can lead to "open the window"
MAX_AGE_HOURS = 6       # aqicn is often hours behind in India; ignore anything older than this
MAX_FUTURE_HOURS = 0.5  # a reading "from the future" means a wrong time zone: ignore it
MIN_STATIONS = 2        # with fewer fresh stations than this, the reading is marked unsure
REMEMBER_SECONDS = 600  # ask aqicn at most once every 10 minutes per city
_memory = {}

# (index low, index high, PM2.5 low, PM2.5 high) in micrograms per cubic metre
US_SCALE = [  # the table aqicn publishes for its PM2.5 number
    (0, 50, 0, 12), (50, 100, 12, 35.4), (100, 150, 35.4, 55.4),
    (150, 200, 55.4, 150.4), (200, 300, 150.4, 250.4),
    (300, 400, 250.4, 350.4), (400, 500, 350.4, 500.4),
]
INDIA_SCALE = [
    (0, 50, 0, 30, "Good"), (50, 100, 30, 60, "Satisfactory"),
    (100, 200, 60, 90, "Moderate"), (200, 300, 90, 120, "Poor"),
    (300, 400, 120, 250, "Very Poor"), (400, 500, 250, 380, "Severe"),
]


def us_index_to_pm25(index):
    """Step 1: US index -> actual amount of PM2.5 in the air."""
    if index < 0:
        raise ValueError("index cannot be negative")
    for i_lo, i_hi, c_lo, c_hi in US_SCALE:
        if index <= i_hi:
            return c_lo + (index - i_lo) * (c_hi - c_lo) / (i_hi - i_lo)
    return 500.4


def pm25_to_india(pm25):
    """Step 2: amount of PM2.5 -> India's index and category."""
    for i_lo, i_hi, c_lo, c_hi, name in INDIA_SCALE:
        if pm25 <= c_hi:
            return round(i_lo + (pm25 - c_lo) * (i_hi - i_lo) / (c_hi - c_lo)), name
    return 500, "Severe"


def age_text(hours):
    minutes = max(0, round(hours * 60))
    if minutes < 60:
        return f"{minutes} min ago"
    return f"{minutes // 60} h {minutes % 60} min ago"


def get_air(city, token):
    """Uses the last reading if it's under 10 minutes old, else fetches a new one."""
    saved = _memory.get(city)
    if not saved or time.monotonic() - saved[0] > REMEMBER_SECONDS:
        reading = fetch_air(city, token)
        if reading is None:
            return None
        saved = _memory[city] = (time.monotonic(), reading)
    reading = saved[1]
    hours = (datetime.now(timezone.utc) - reading["measured"]).total_seconds() / 3600
    return {**reading, "age": age_text(hours)}


def ask(path, token, **extra):
    """Asks aqicn one question. Returns the answer, or None. Never prints the token."""
    try:
        reply = requests.get(f"https://api.waqi.info/{path}/",
                             params={"token": token, **extra}, timeout=10).json()
        return reply["data"] if reply["status"] == "ok" else None
    except (requests.RequestException, KeyError, TypeError, ValueError):
        return None


def find_stations(city, token):
    """Lists the city's stations, most recently updated first."""
    place = CITIES[city]
    low_lat, high_lat, low_lon, high_lon = place["box"]
    found = {}
    for word in place["search"]:
        for item in ask("search", token, keyword=word) or []:
            try:
                lat, lon = item["station"]["geo"]
                float(item["aqi"])  # stations with no reading show "-"
                if low_lat <= lat <= high_lat and low_lon <= lon <= high_lon:
                    found[item["uid"]] = item["time"]["vtime"]
            except (KeyError, TypeError, ValueError):
                continue
    newest = sorted(found, key=found.get, reverse=True)[:MOST_STATIONS]
    paths = [f"feed/@{uid}" for uid in newest]
    return paths + ([f"feed/{place['main']}"] if place["main"] else [])


def read_city(city, token):
    """Reads every station found, counting each one once."""
    with ThreadPoolExecutor() as pool:
        found = list(pool.map(lambda path: fetch_station(path, token), find_stations(city, token)))
    return list({s["name"]: s for s in found if s}.values())


def fetch_air(city, token):
    """Leans to the smokier stations, so advice errs on the safe side.

    Picks the station 3/4 of the way up when sorted from cleanest to smokiest.
    If there are too few fresh stations, it uses older ones but marks them "unsure".
    """
    stations = read_city(city, token)
    fresh = [s for s in stations if s["age_hours"] <= FRESH_HOURS]
    print(f"[air] {city}: {len(fresh)} fresh and {len(stations) - len(fresh)} older station(s)")
    if not stations:
        return None
    unsure = len(fresh) < MIN_STATIONS
    ordered = sorted(stations if unsure else fresh, key=lambda s: s["pm25"])
    pick = ordered[min(len(ordered) - 1, (3 * len(ordered)) // 4)]
    aqi, category = pm25_to_india(pick["pm25"])
    return {"city": city.title(), "aqi": aqi, "category": category,
            "station": pick["name"], "measured": pick["time"], "unsure": unsure}


def fetch_station(path, token):
    """Returns one station's reading, or None if it is missing, too old or has a bad clock."""
    data = ask(path, token)
    try:
        measured = datetime.fromisoformat(data["time"]["iso"])
        if measured.tzinfo is None:           # no time zone given: can't trust the age
            return None
        age = (datetime.now(timezone.utc) - measured).total_seconds() / 3600
        if age > MAX_AGE_HOURS or age < -MAX_FUTURE_HOURS:
            return None
        return {"name": data["city"]["name"], "time": measured, "age_hours": age,
                "pm25": us_index_to_pm25(float(data["iaqi"]["pm25"]["v"]))}
    except (KeyError, TypeError, ValueError):
        return None


if __name__ == "__main__":  # run "python air.py" to see every station and its age
    from bot import read_tokens
    key = read_tokens()["AQICN_TOKEN"]
    for name in CITIES:
        print(f"\n{name.upper()}")
        for s in sorted(read_city(name, key), key=lambda s: s["age_hours"]):
            index, level = pm25_to_india(s["pm25"])
            print(f"  {age_text(s['age_hours']):>16} | {level:<12} {index:>3} | {s['name']}")
        print("  Bot's answer:", {k: v for k, v in (get_air(name, key) or {}).items() if k in ("category", "aqi", "station", "age", "unsure")})
