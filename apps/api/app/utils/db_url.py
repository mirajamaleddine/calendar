"""
asyncpg does not accept libpq-style query parameters such as ``sslmode``
or ``channel_binding``.  This helper strips those params and translates
``sslmode=require|verify-*`` to ``connect_args={"ssl": True}``.
"""

from typing import Dict, Tuple
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

_SSL_MODES = {"require", "verify-ca", "verify-full", "allow", "prefer"}
_STRIP_PARAMS = {"sslmode", "channel_binding"}


def asyncpg_url(raw: str) -> Tuple[str, Dict]:
    """
    Return ``(clean_url, connect_args)`` safe to pass to
    ``create_async_engine``.
    """
    parsed = urlparse(raw)
    params = {k: v[0] for k, v in parse_qs(parsed.query).items()}

    ssl_mode = params.pop("sslmode", None)
    for key in _STRIP_PARAMS - {"sslmode"}:
        params.pop(key, None)

    clean_url = urlunparse(
        parsed._replace(query=urlencode(params) if params else "")
    )
    connect_args: Dict = {}
    if ssl_mode in _SSL_MODES:
        connect_args["ssl"] = True

    return clean_url, connect_args
