from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.deps import get_current_user, get_supabase

router = APIRouter(prefix="/projects", tags=["projects"])

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None

@router.post("")
def create_project(req: ProjectCreate, user=Depends(get_current_user)):
    sb = get_supabase()
    sb.postgrest.auth(user["token"])
    try:
        res = sb.table("projects").insert({
            "user_id": user["id"],
            "name": req.name,
            "description": req.description,
        }).execute()
        return res.data[0]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("")
def list_projects(user=Depends(get_current_user)):
    sb = get_supabase()
    sb.postgrest.auth(user["token"])
    try:
        res = sb.table("projects").select("*").order("created_at", desc=True).execute()
        return res.data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{project_id}")
def get_project(project_id: str, user=Depends(get_current_user)):
    sb = get_supabase()
    sb.postgrest.auth(user["token"])
    try:
        res = sb.table("projects").select("*").eq("id", project_id).single().execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Project not found")
        return res.data
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=404, detail="Project not found")

@router.delete("/{project_id}")
def delete_project(project_id: str, user=Depends(get_current_user)):
    sb = get_supabase()
    sb.postgrest.auth(user["token"])
    try:
        res = sb.table("projects").delete().eq("id", project_id).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Project not found")
        return {"deleted": True, "id": project_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))