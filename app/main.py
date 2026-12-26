from fastapi import FastAPI
from app.config import SUPABASE_URL, GROQ_API_KEY
from app.routers import auth, projects, requirements, test_cases

app = FastAPI(title="TestPilot AI", version="0.1.0")
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(requirements.router)
app.include_router(test_cases.router)

@app.get("/health")
def health():
    return {
        "status": "ok",
        "supabase_configured": bool(SUPABASE_URL),
        "groq_configured": bool(GROQ_API_KEY),
    }