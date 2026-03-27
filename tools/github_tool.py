import os, time, hashlib, requests
from dotenv import load_dotenv
load_dotenv()

_cache = {}
TTL    = 300  # 5 minutes

def _key(q, limit): return hashlib.md5(f"gh_{q}_{limit}".encode()).hexdigest()

def search_repos(query: str, limit: int = 3) -> dict:
    k = _key(query, limit)
    if k in _cache and time.time() - _cache[k]["ts"] < TTL:
        print(f"[CACHE] GitHub hit for '{query}'")
        return _cache[k]["data"]
    try:
        r = requests.get(
            f"https://api.github.com/search/repositories?q={query}&sort=stars&per_page={limit}",
            headers={"Authorization": f"token {os.getenv('GITHUB_TOKEN')}"},
            timeout=10
        )
        items = r.json().get("items", [])
        result = {"repos": [{"name": i["full_name"], "stars": i["stargazers_count"], "description": i["description"]} for i in items]}
        _cache[k] = {"data": result, "ts": time.time()}
        print(f"[CACHE] GitHub stored for '{query}'")
        return result
    except Exception as e:
        return {"error": str(e)}