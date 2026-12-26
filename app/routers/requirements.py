from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.deps import get_current_user, get_supabase
from app.services.ai import analyze_requirements

router = APIRouter(prefix="/requirements", tags=["requirements"])

class RequirementUpload(BaseModel):
    project_id: str
    file_name: str | None = None
    content: str

@router.post("/upload")
def upload_requirement(req: RequirementUpload, user=Depends(get_current_user)):
    """Save requirement text to a project."""
    sb = get_supabase()
    sb.postgrest.auth(user["token"])

    # Verify the project exists and belongs to this user
    proj = sb.table("projects").select("id").eq("id", req.project_id).single().execute()
    if not proj.data:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        res = sb.table("requirements").insert({
            "project_id": req.project_id,
            "file_name": req.file_name,
            "content": req.content,
        }).execute()
        return res.data[0]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/analyze")
def analyze(req: RequirementUpload, user=Depends(get_current_user)):
    """Run Groq AI analysis on requirement text (does not save yet)."""
    try:
        result = analyze_requirements(req.content)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {e}")