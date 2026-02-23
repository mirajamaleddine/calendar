"""
Auth dependency with two modes:

  PRODUCTION  — Clerk JWT is validated against the JWKS endpoint.
  DEV BYPASS  — Set DEV_BYPASS_AUTH=true and pass `x-dev-user-id: <any-id>`
                header to skip JWT entirely.  Never enable in production.
"""

import logging
from typing import Annotated, Optional

import httpx
from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# auto_error=False so we can handle missing-token ourselves and give a
# consistent error shape regardless of which mode is active.
_bearer_scheme = HTTPBearer(auto_error=False)

_jwks_cache: Optional[dict] = None


async def _get_jwks() -> dict:
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache
    settings = get_settings()
    async with httpx.AsyncClient() as client:
        resp = await client.get(settings.clerk_jwks_url, timeout=10)
        resp.raise_for_status()
        _jwks_cache = resp.json()
    return _jwks_cache  # type: ignore[return-value]


def _auth_error(message: str = "Could not validate credentials") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"message": message, "code": "UNAUTHORIZED"},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    request: Request,
    credentials: Annotated[
        Optional[HTTPAuthorizationCredentials], Depends(_bearer_scheme)
    ] = None,
    x_dev_user_id: Annotated[Optional[str], Header(alias="x-dev-user-id")] = None,
) -> str:
    """
    Returns the authenticated user_id as a plain string.

    - DEV mode  (DEV_BYPASS_AUTH=true): reads ``x-dev-user-id`` header.
    - PROD mode: verifies Clerk RS256 JWT and extracts the ``sub`` claim.
    """
    settings = get_settings()

    # ── DEV bypass ────────────────────────────────────────────────────────────
    if settings.dev_bypass_auth:
        if not x_dev_user_id:
            raise _auth_error(
                "DEV_BYPASS_AUTH is enabled — pass x-dev-user-id header."
            )
        logger.debug("DEV auth bypass: user_id=%s", x_dev_user_id)
        return x_dev_user_id

    # ── Clerk JWT validation ──────────────────────────────────────────────────
    if credentials is None:
        raise _auth_error("Authorization header is required.")

    token = credentials.credentials
    try:
        jwks = await _get_jwks()
        header = jwt.get_unverified_header(token)
        signing_key = next(
            (k for k in jwks.get("keys", []) if k["kid"] == header.get("kid")),
            None,
        )
        if signing_key is None:
            raise _auth_error("No matching signing key found.")

        payload = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            options={"verify_aud": False},
        )
        user_id: Optional[str] = payload.get("sub")
        if not user_id:
            raise _auth_error()
        return user_id

    except JWTError as exc:
        logger.warning("JWT validation failed: %s", exc)
        raise _auth_error() from exc


# Convenience annotation — use as a route parameter type.
CurrentUser = Annotated[str, Depends(get_current_user)]
