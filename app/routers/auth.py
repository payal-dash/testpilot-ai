from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from supabase import create_client
from app.config import SUPABASE_URL, SUPABASE_KEY

router = APIRouter(prefix="/auth", tags=["auth"])

def get_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

class SignUpRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str | None = None

class SignInRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/signup")
async def signup(req: SignUpRequest):
    try:
        sb = get_supabase()
        res = sb.auth.sign_up({
            "email": req.email,
            "password": req.password,
            "options": {"data": {"full_name": req.full_name}},
        })
        return {"user_id": str(res.user.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/signin")
async def signin(req: SignInRequest):
    try:
        sb = get_supabase()
        res = sb.auth.sign_in_with_password({
            "email": req.email,
            "password": req.password,
        })
        return {"access_token": res.session.access_token}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid credentials")