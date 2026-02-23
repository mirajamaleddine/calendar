import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.routers import ai, events

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title="Chronos API",
    version="0.1.0",
    description="AI-powered event scheduler API",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global error handler ──────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(
        status_code=500,
        content={"data": None, "error": {"message": "Internal server error"}, "meta": {}},
    )


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(events.router, prefix="/events", tags=["events"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["system"])
async def health() -> dict:
    return {"data": {"status": "ok"}, "error": None, "meta": {}}
