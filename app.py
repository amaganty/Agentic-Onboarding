from fastapi import FastAPI
from pydantic import BaseModel
from agent.onboarding_agent import run_onboarding
from agent.state import OnboardingState
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI(title="Agent Onboarding (MCP)")

class OnboardingRequest(BaseModel):
    full_name: str
    email: str
    company: str
    plan: str
    country: str | None = None

@app.post("/onboard")
async def onboard(req: OnboardingRequest):
    state = OnboardingState(raw_payload=req.model_dump())
    state = await run_onboarding(state)

    if state.errors:
        return{
            "ok": False,
            "steps": state.steps,
            "errors": state.errors,
            "outputs": state.outputs,
        }
    return {
        "ok": True,
        "steps": state.steps,
        "customer_id": state.customer_id,
        "outputs": state.outputs,
    }

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

@app.get("/")
def home():
    return FileResponse(os.path.join(BASE_DIR,"static", "index.html"))