from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest


router = APIRouter(tags=["system"])


@router.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}


@router.get("/metrics")
async def metrics():
    data = generate_latest()
    return PlainTextResponse(data.decode(), media_type=CONTENT_TYPE_LATEST)

