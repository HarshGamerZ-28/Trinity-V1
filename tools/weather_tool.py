import os, time, hashlib, requests, datetime
from dotenv import load_dotenv
load_dotenv()

_cache = {}
TTL    = 600

def _key(city): return hashlib.md5(f"wx_{city.lower()}".encode()).hexdigest()

def get_weather(city: str) -> dict:
    k = _key(city)
    if k in _cache and time.time() - _cache[k]["ts"] < TTL:
        print(f"[CACHE] Weather hit for '{city}'")
        return _cache[k]["data"]
    try:
        api_key = os.getenv('OPENWEATHER_API_KEY')

        r = requests.get(
            f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric",
            timeout=10
        )
        d = r.json()

        utc_offset = d.get("timezone", 0)
        local_time = datetime.datetime.utcnow() + datetime.timedelta(seconds=utc_offset)
        utc_h      = utc_offset // 3600
        utc_str    = f"UTC{'+' if utc_h >= 0 else ''}{utc_h}"

        result = {
            "city":       d["name"],
            "country":    d["sys"]["country"],
            "temp":       f"{d['main']['temp']}°C",
            "feels_like": f"{d['main']['feels_like']}°C",
            "condition":  d["weather"][0]["description"],
            "humidity":   f"{d['main']['humidity']}%",
            "wind":       f"{d['wind']['speed']} m/s",
            "visibility": f"{d.get('visibility', 0) // 1000} km",
            "local_time": local_time.strftime("%I:%M %p"),
            "timezone":   utc_str,
        }

        _cache[k] = {"data": result, "ts": time.time()}
        print(f"[CACHE] Weather stored for '{city}'")
        return result

    except Exception as e:
        return {"error": str(e)}