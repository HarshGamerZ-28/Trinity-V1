from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from agents.planner import plan
from agents.executor import execute
from agents.verifier import verify, summarize
from llm.client import get_token_cost

app = FastAPI(title="Trinity-V1")

# 📂 Mount Static Files
app.mount("/static", StaticFiles(directory="static"), name="static")

class TaskRequest(BaseModel):
    task: str

class ExecutorRequest(BaseModel):
    steps: list

class PlanInput(BaseModel):
    plan: dict

class ExecutionInput(BaseModel):
    task: str
    results: list

@app.get("/")
def get_index():
    return FileResponse("static/index.html")

@app.post("/run")
def run_task(request: TaskRequest):
    task     = request.task
    planned  = plan(task)
    executed = execute(planned)
    verified = verify(task, executed)
    summary  = summarize(task, verified)
    cost     = get_token_cost()
    return {
        "agent_pipeline": "Planner → Executor → Verifier",
        "plan": planned,
        "results": executed,
        "verified_output": verified,
        "summary": summary,
        "cost": cost
    }

@app.post("/plan")
def plan_only(request: TaskRequest):
    task    = request.task
    planned = plan(task)
    cost    = get_token_cost()
    return {
        "agent": "Planner",
        "task": task,
        "plan": planned,
        "note": "Plan only. Use /run to execute.",
        "cost": cost
    }

@app.post("/execute-from-plan")
def execute_from_plan(request: PlanInput):
    executed = execute(request.plan)
    verified = verify("Execute this plan", executed)
    summary  = summarize("Execute this plan", verified)
    cost     = get_token_cost()
    return {
        "plan": request.plan,
        "results": executed,
        "verified_output": verified,
        "summary": summary,
        "cost": cost
    }

@app.post("/verify-from-execution")
def verify_from_execution(request: ExecutionInput):
    verified = verify(request.task, request.results)
    summary  = summarize(request.task, verified)
    cost     = get_token_cost()
    return {
        "task": request.task,
        "verified_output": verified,
        "summary": summary,
        "cost": cost
    }

@app.post("/agent/planner")
def run_planner_agent(request: TaskRequest):
    return {
        "agent": "Planner",
        "description": "Converts natural language to JSON plan. No APIs called.",
        "output": plan(request.task),
        "cost": get_token_cost()
    }

@app.post("/agent/executor")
def run_executor_agent(request: ExecutorRequest):
    results = execute({"steps": request.steps})
    return {
        "agent": "Executor",
        "description": "Executes tool calls. No LLM involved.",
        "output": results
    }

@app.post("/agent/verifier")
def run_verifier_agent(request: TaskRequest):
    dummy = [{"step": 1, "tool": "ManualInput", "action": "input", "result": {"data": request.task}, "status": "success"}]
    return {
        "agent": "Verifier",
        "description": "Validates and formats results.",
        "output": verify(request.task, dummy),
        "cost": get_token_cost()
    }

@app.get("/agents")
def list_agents():
    return {
        "agents": [
            {"name": "Planner", "endpoint": "/agent/planner", "method": "POST", "uses_llm": True, "uses_apis": False},
            {"name": "Executor", "endpoint": "/agent/executor", "method": "POST", "uses_llm": False, "uses_apis": True},
            {"name": "Verifier", "endpoint": "/agent/verifier", "method": "POST", "uses_llm": True, "uses_apis": False}
        ],
        "full_pipeline": "/run"
    }

@app.get("/")
def serve_index():
    return FileResponse("index.html")

@app.get("/style.css")
def serve_css():
    return FileResponse("style.css")

@app.get("/script.js")
def serve_js():
    return FileResponse("script.js")