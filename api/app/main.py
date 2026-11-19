import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import Environment, settings
from app.db import engine
from app.routers import links, redirect

logging.basicConfig(level=settings.log_level.upper())
logger = logging.getLogger(__name__)

app = FastAPI(title="URL Shortener API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_allowed_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(links.router)
app.include_router(redirect.router)

logger.info(
    "Service starting in environment=%s port=%s log_level=%s",
    settings.app_env.value,
    settings.port,
    settings.log_level,
)


@app.exception_handler(RequestValidationError)
async def request_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Expose invalid client input as a 400 without leaking server details."""
    return JSONResponse(status_code=400, content={"detail": jsonable_encoder(exc.errors())})


@app.exception_handler(Exception)
async def unexpected_error(_: Request, exc: Exception) -> JSONResponse:
    """Do not expose internal error details in production responses."""
    logger.exception("Unhandled request error")
    body: dict[str, str] = {"detail": "Internal Server Error"}
    if settings.app_env is not Environment.production:
        body["details"] = str(exc)
    return JSONResponse(status_code=500, content=body)


@app.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}


@app.get("/live")
def live() -> dict[str, str]:
    """Liveness: the process can answer HTTP requests."""
    return {"status": "live"}


@app.get("/ready")
def ready() -> dict[str, str]:
    """Readiness: the service can reach its required database."""
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
    except Exception as exc:
        raise HTTPException(status_code=503, detail="service dependencies are unavailable") from exc
    return {"status": "ready"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=settings.port, reload=True)
