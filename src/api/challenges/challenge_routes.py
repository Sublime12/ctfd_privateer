from fastapi import APIRouter

router = APIRouter(prefix="/challenges")


@router.get("/", summary="challenges router")
def welcome_challenge():
    return {"message": "welcome challenges"}
