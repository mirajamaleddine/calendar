import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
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

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Exception handlers ────────────────────────────────────────────────────────

def _error_body(message: str, code: str, fields=None, meta=None) -> dict:
    error: dict = {"message": message, "code": code}
    if fields is not None:
        error["fields"] = fields
    return {"data": None, "error": error, "meta": meta}


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    # Routers raise HTTPException with detail as a dict containing message/code.
    # Fall back gracefully if detail is a plain string (e.g. from third-party deps).
    if isinstance(exc.detail, dict):
        error = exc.detail
    else:
        error = {"message": str(exc.detail), "code": _http_status_to_code(exc.status_code)}

    return JSONResponse(
        status_code=exc.status_code,
        content={"data": None, "error": error, "meta": None},
        headers=dict(exc.headers) if exc.headers else None,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    fields = [
        {
            "field": ".".join(str(loc) for loc in err["loc"][1:]),
            "message": err["msg"],
        }
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=_error_body(
            message="Request validation failed.",
            code="VALIDATION_ERROR",
            fields=fields,
        ),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(
        status_code=500,
        content=_error_body(message="Internal server error.", code="INTERNAL_ERROR"),
    )


def _http_status_to_code(status_code: int) -> str:
    return {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMITED",
    }.get(status_code, "ERROR")


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(events.router, prefix="/events", tags=["events"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["system"])
async def health() -> dict:
    return {"data": {"status": "ok"}, "error": None, "meta": {}}
