from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.deps import get_current_user, get_supabase
from app.services.ai import analyze_requirements, generate_test_cases

router = APIRouter(prefix="/test_cases", tags=["test_cases"])

class GenerateRequest(BaseModel):
    project_id: str
    requirement_id: str

@router.post("/generate")
def generate(req: GenerateRequest, user=Depends(get_current_user)):
    """Read a saved requirement, ask AI to design test cases, save them as drafts."""
    sb = get_supabase()
    sb.postgrest.auth(user["token"])

    req_row = sb.table("requirements").select("*").eq("id", req.requirement_id).single().execute()
    if not req_row.data:
        raise HTTPException(status_code=404, detail="Requirement not found")

    requirement_text = req_row.data["content"]

    try:
        analyzed = analyze_requirements(requirement_text)
        atoms = analyzed.get("requirements", [])
        all_cases = []

        for atom in atoms:
            cases = generate_test_cases(atom.get("text", ""))
            for c in cases:
                all_cases.append({
                    "project_id": req.project_id,
                    "requirement_id": req.requirement_id,
                    "title": c.get("title", "Untitled test case"),
                    "steps": c.get("steps", ""),
                    "expected_result": c.get("expected_result", ""),
                    "status": "draft",
                })

        if not all_cases:
            raise HTTPException(status_code=500, detail="AI returned no test cases")

        inserted = sb.table("test_cases").insert(all_cases).execute()
        return {"count": len(inserted.data), "test_cases": inserted.data}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test generation failed: {e}")

@router.get("")
def list_test_cases(project_id: str, user=Depends(get_current_user)):
    """List all test cases for a project."""
    sb = get_supabase()
    sb.postgrest.auth(user["token"])
    try:
        res = sb.table("test_cases").select("*").eq("project_id", project_id).order("created_at").execute()
        return res.data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class StatusUpdate(BaseModel):
    status: str

@router.patch("/{test_case_id}/status")
def update_status(test_case_id: str, req: StatusUpdate, user=Depends(get_current_user)):
    """Human review: approve or reject a test case."""
    if req.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'")
    sb = get_supabase()
    sb.postgrest.auth(user["token"])
    try:
        res = sb.table("test_cases").update({"status": req.status}).eq("id", test_case_id).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Test case not found")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))