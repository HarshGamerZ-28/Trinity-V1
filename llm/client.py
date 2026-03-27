import os, hashlib, time
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client       = Groq(api_key=os.getenv("GROQ_API_KEY"))
total_tokens = 0

_llm_cache = {}
LLM_TTL    = 600

def _cache_key(system: str, user: str) -> str:
    return hashlib.md5(f"{system}||{user}".encode()).hexdigest()

def call_llm(system_prompt: str, user_message: str) -> str:
    global total_tokens
    key = _cache_key(system_prompt, user_message)

    if key in _llm_cache:
        entry = _llm_cache[key]
        if time.time() - entry["ts"] < LLM_TTL:
            print(f"[CACHE] LLM hit — skipping Groq call")
            return entry["response"]

    # Try models in order — fallback if one hits rate limit
    models = [
        "llama-3.1-8b-instant",       # smallest, fastest, saves tokens
        "llama-3.3-70b-versatile",    # original
        "gemma2-9b-it",               # google model on groq
    ]

    last_error = None
    for model in models:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_message}
                ],
                temperature=0.2,
                max_tokens=1024,
            )
            text = response.choices[0].message.content
            total_tokens += response.usage.total_tokens
            _llm_cache[key] = {"response": text, "ts": time.time()}
            print(f"[LLM] Used model: {model} — tokens: {response.usage.total_tokens}")
            return text
        except Exception as e:
            print(f"[LLM] Model {model} failed: {e}")
            last_error = e
            continue

    raise Exception(f"All models failed. Last error: {last_error}")

def get_token_cost() -> dict:
    cost = total_tokens * 0.00000059
    return {"total_tokens": total_tokens, "estimated_cost_usd": round(cost, 6)}