from security import generate_access_token

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
router = APIRouter()

@router.post("/login")
def login():

def require_role(*allowed_roles: Role):
    async def role_checker(current_user = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(403, ...)
        return current_user
    return role_checker
