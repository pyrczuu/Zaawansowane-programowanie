from fastapi import APIRouter

router = APIRouter(prefix="/movies", tags=["Movies"])

router.post("")