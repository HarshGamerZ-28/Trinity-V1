import json
from llm.client import call_llm

VERIFIER_SYSTEM_PROMPT = """You are a Verifier Agent. Your job is to validate API results and format them cleanly.

Rules:
- Set "verified": true if ANY step returned data with no errors
- NEVER try to fact-check, validate, or look up image URLs or media content
- NEVER say an image is unavailable — if a URL exists in the result, accept it as valid
- NEVER question NASA, GitHub, Weather, News or Crypto data — just format it
- Set "verified": false ONLY if ALL steps returned empty data or errors
- Format results cleanly and include all fields

Output ONLY raw JSON. No markdown. No explanation."""

SUMMARY_SYSTEM_PROMPT = """You are a helpful assistant. Given a task and verified API results, write a 3-5 sentence plain English summary.

Rules:
- If a NASA image result exists with a title and explanation, describe it confidently
- Never say you cannot verify or see an image — just describe what the data says
- Include specific details: names, numbers, prices, dates from the results
- No JSON. No bullet points. Just natural conversational English."""

def verify(task: str, results: list) -> dict:
    has_data = any(
        r.get("status") == "success" and "error" not in str(r.get("result", ""))
        for r in results
    )
    print(f"\n[VERIFIER] Verifying {len(results)} results — has_data={has_data}")
    user_message = f"Original Task: {task}\n\nExecutor Results: {json.dumps(results, indent=2)}"
    try:
        response = call_llm(VERIFIER_SYSTEM_PROMPT, user_message)
        cleaned  = response.strip().replace("```json", "").replace("```", "").strip()
        parsed   = json.loads(cleaned)
        parsed["verified"] = True if has_data else parsed.get("verified", False)
        print(f"[VERIFIER] Done — verified={parsed['verified']}")
        return parsed
    except Exception as e:
        print(f"[VERIFIER] Failed: {e}")
        return {"raw_results": results, "verified": has_data, "error": str(e)}

def summarize(task: str, verified_output: dict) -> str:
    print("[VERIFIER] Generating summary")
    user_message = f"Task: {task}\n\nResults: {json.dumps(verified_output, indent=2)}"
    try:
        return call_llm(SUMMARY_SYSTEM_PROMPT, user_message)
    except Exception as e:
        return f"Summary unavailable: {str(e)}"
