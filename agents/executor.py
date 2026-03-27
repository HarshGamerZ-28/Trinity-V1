import time
import asyncio
from tools.github_tool import search_repos
from tools.weather_tool import get_weather
from tools.news_tool import get_news
from tools.crypto_tool import get_crypto_price
from tools.nasa_tool import get_apod

TOOL_MAP = {
    "GitHubTool":  {"search_repos": search_repos},
    "WeatherTool": {"get_weather": get_weather},
    "NewsTool":    {"get_news": get_news},
    "CryptoTool":  {"get_crypto_price": get_crypto_price},
    "NASATool":    {"get_apod": get_apod},
}

MAX_RETRIES = 3
RETRY_DELAY = 1  # seconds

def execute_step(step: dict) -> dict:
    """
    Executor Agent — reads one step from the Planner's JSON plan
    and calls the appropriate tool. Retries up to 3 times on failure.
    Pure Python logic — no LLM involved here.
    """
    tool_name = step.get("tool")
    action    = step.get("action")
    params    = step.get("params", {})

    print(f"\n[EXECUTOR] Step {step.get('step')} — calling {tool_name}.{action} with {params}")

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            if tool_name not in TOOL_MAP:
                raise ValueError(f"Unknown tool: {tool_name}")
            if action not in TOOL_MAP[tool_name]:
                raise ValueError(f"Unknown action: {action} for {tool_name}")

            fn = TOOL_MAP[tool_name][action]
            result = fn(**params)

            if "error" in result:
                raise Exception(result["error"])

            print(f"[EXECUTOR] Step {step.get('step')} succeeded on attempt {attempt}")
            return {
                "step": step["step"],
                "tool": tool_name,
                "action": action,
                "params": params,
                "result": result,
                "status": "success",
                "attempts": attempt
            }

        except Exception as e:
            print(f"[EXECUTOR] Attempt {attempt} failed: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
            else:
                return {
                    "step": step["step"],
                    "tool": tool_name,
                    "action": action,
                    "params": params,
                    "result": {"error": str(e)},
                    "status": "failed",
                    "attempts": attempt
                }

async def execute_all_async(steps: list) -> list:
    """Run all steps in parallel using asyncio."""
    loop = asyncio.get_event_loop()
    tasks = [loop.run_in_executor(None, execute_step, step) for step in steps]
    return await asyncio.gather(*tasks)

def execute(plan: dict) -> list:
    """
    Entry point for Executor Agent.
    Runs all plan steps in PARALLEL for maximum speed.
    """
    steps = plan.get("steps", [])
    if not steps:
        print("[EXECUTOR] No steps to execute")
        return []
    print(f"[EXECUTOR] Running {len(steps)} steps in parallel")
    return asyncio.run(execute_all_async(steps))