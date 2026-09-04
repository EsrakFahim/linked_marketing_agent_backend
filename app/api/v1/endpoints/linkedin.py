from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def linkedin_endpoint():
    return {"message": "LinkedIn endpoint"}