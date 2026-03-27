import os, time, hashlib, requests
from dotenv import load_dotenv
load_dotenv()

_cache = {}
TTL    = 3600  # 1 hour — NASA picture only changes once a day

def _key(date): return hashlib.md5(f"nasa_{date}".encode()).hexdigest()

def get_apod(date: str = None) -> dict:
    k = _key(date or "today")
    if k in _cache and time.time() - _cache[k]["ts"] < TTL:
        print(f"[CACHE] NASA hit for date={date or 'today'}")
        return _cache[k]["data"]
    try:
        url = f"https://api.nasa.gov/planetary/apod?api_key={os.getenv('NASA_API_KEY')}"
        if date:
            url += f"&date={date}"
        r = requests.get(url, timeout=10)
        d = r.json()
        result = {
            "title":       d["title"],
            "date":        d["date"],
            "explanation": d["explanation"][:300],
            "url":         d.get("url"),
            "hdurl":       d.get("hdurl")
        }
        _cache[k] = {"data": result, "ts": time.time()}
        print(f"[CACHE] NASA stored for date={date or 'today'}")
        return result
    except Exception as e:
        return {"error": str(e)}