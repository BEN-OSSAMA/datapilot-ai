import logging
import time

from fastapi import Request

logger = logging.getLogger("uvicorn.error")


async def log_request(request: Request, call_next):
    start = time.monotonic()
    code = 500
    try:
        response = await call_next(request)
        code = response.status_code
        return response
    finally:
        route = getattr(request.scope.get("route"), "path", "unmatched")
        logger.info(
            "method=%s route=%s status=%d elapsed_ms=%d",
            request.method,
            route,
            code,
            (time.monotonic() - start) * 1000,
        )
