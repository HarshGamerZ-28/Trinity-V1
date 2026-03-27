import os, time, hashlib, requests
from dotenv import load_dotenv
load_dotenv()

_cache = {}
TTL    = 300  # 5 minutes

def _key(query, limit): return hashlib.md5(f"news_{query}_{limit}".encode()).hexdigest()

def get_news(query: str, limit: int = 3) -> dict:
    k = _key(query, limit)
    if k in _cache and time.time() - _cache[k]["ts"] < TTL:
        print(f"[CACHE] News hit for '{query}'")
        return _cache[k]["data"]
    try:
        r = requests.get(
            f"https://newsapi.org/v2/everything?q={query}&language=en&pageSize={limit}&apiKey={os.getenv('NEWS_API_KEY')}",
            timeout=10
        )
        articles = r.json().get("articles", [])
        result = {"articles": [{"title": a["title"], "source": a["source"]["name"], "url": a["url"]} for a in articles]}
        _cache[k] = {"data": result, "ts": time.time()}
        print(f"[CACHE] News stored for '{query}'")
        return result
    except Exception as e:
        return {"error": str(e)}