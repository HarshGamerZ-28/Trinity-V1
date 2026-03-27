import time, hashlib, requests

_cache = {}
TTL    = 60  # 1 minute — crypto prices change fast

def _key(coin): return hashlib.md5(f"crypto_{coin.lower()}".encode()).hexdigest()

def get_crypto_price(coin: str) -> dict:
    k = _key(coin)
    if k in _cache and time.time() - _cache[k]["ts"] < TTL:
        print(f"[CACHE] Crypto hit for '{coin}'")
        return _cache[k]["data"]
    try:
        r = requests.get(
            f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd,inr",
            timeout=10
        )
        result = {"coin": coin, "prices": r.json().get(coin, {})}
        _cache[k] = {"data": result, "ts": time.time()}
        print(f"[CACHE] Crypto stored for '{coin}'")
        return result
    except Exception as e:
        return {"error": str(e)}