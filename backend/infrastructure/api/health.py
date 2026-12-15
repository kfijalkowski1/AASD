# Opcjonalnie dodajesz backend/infrastructure/api/health.py jako drugi router.
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return {"status": "OK"}
