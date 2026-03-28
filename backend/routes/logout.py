from fastapi import APIRouter, Response, status

router = APIRouter()


@router.post("/logout", status_code=status.HTTP_200_OK)
def logout(response: Response) -> dict:
    """Clear auth cookie and end the current session."""
    response.delete_cookie(
        key="access_token",
        samesite="lax",
        secure=False,
    )
    return {"message": "Logged out successfully"}
