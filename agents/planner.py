import json
from llm.client import call_llm

PLANNER_SYSTEM_PROMPT = """You are a Master Planner Agent. Your ONLY job is to THINK and PLAN.
You must NEVER execute anything. NEVER call any API. NEVER answer the question yourself.

Given a user task, break it down into a JSON plan with a "steps" array.
Each step must have: step (number), tool (string), action (string), params (object).

Available tools:
- GitHubTool: search_repos(query, limit)
- WeatherTool: get_weather(city)
- NewsTool: get_news(query, limit)
- CryptoTool: get_crypto_price(coin)
- NASATool: get_apod(date) — date format YYYY-MM-DD, omit for today

Date reference: today is 2026-03-23. Yesterday is 2026-03-22.

Output ONLY raw JSON. No markdown. No explanation. No extra text.

Example output:
{"steps": [
  {"step": 1, "tool": "GitHubTool", "action": "search_repos", "params": {"query": "python", "limit": 3}},
  {"step": 2, "tool": "CryptoTool", "action": "get_crypto_price", "params": {"coin": "bitcoin"}}
]}"""

def plan(task: str) -> dict:
    print(f"\n[PLANNER] Received task: {task}")
    try:
        response = call_llm(PLANNER_SYSTEM_PROMPT, task)
        cleaned  = response.strip().replace("```json", "").replace("```", "").strip()
        result   = json.loads(cleaned)
        print(f"[PLANNER] Generated {len(result.get('steps', []))} steps")
        return result
    except Exception as e:
        print(f"[PLANNER] Failed: {e}")
        return {"steps": [], "error": str(e)}