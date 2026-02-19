import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import httpx

from app.web_interface.routes import generation, system, webhooks
from app.web_interface.routes.iam import auth, balance

from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.logging_config import setup_logging
from app.core.metrics import api_requests_total, request_latency_seconds
from app.domain.errors import (
    DomainError,
    JobNotFound,
    NotEnoughBalance,
    Unauthorized,
    UpstreamProviderError,
)


logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)


@app.exception_handler(NotEnoughBalance)
async def not_enough_balance_handler(_: Request, exc: NotEnoughBalance) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(JobNotFound)
async def job_not_found_handler(_: Request, exc: JobNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(Unauthorized)
async def unauthorized_handler(_: Request, exc: Unauthorized) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": str(exc)})


@app.exception_handler(UpstreamProviderError)
async def upstream_provider_error_handler(
    _: Request, exc: UpstreamProviderError
) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(httpx.HTTPError)
async def httpx_error_handler(_: Request, exc: httpx.HTTPError) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": "Upstream provider error"})


@app.exception_handler(DomainError)
async def domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.middleware("http")
async def metric_middleware(request: Request, call_next):
    start = time.time()
    response = None
    try:
        response = await call_next(request)
        return response
    finally:
        path = request.url.path
        method = request.method
        api_requests_total.labels(path=path, method=method).inc()
        request_latency_seconds.labels(path=path, method=method).observe(
            time.time() - start
        )


app.include_router(system.router)
app.include_router(auth.router)
app.include_router(balance.router)
app.include_router(generation.router)
app.include_router(webhooks.router)

