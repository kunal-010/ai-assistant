import logging
import time
import uuid
from collections.abc import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from src.core.security import TokenError, decode_token

logger = logging.getLogger(__name__)


class RequestLogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id

        # Add request_id to logging context if possible or just log it
        # For simple setups, we just include it in the log message

        start_time = time.time()

        logger.info(
            f"Request started: {request.method} {request.url}",
            extra={
                "request_id": request_id,
                "client_ip": request.client.host if request.client else "unknown",
                "method": request.method,
                "path": request.url.path,
            },
        )

        try:
            response = await call_next(request)

            process_time = time.time() - start_time
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(process_time)

            logger.info(
                (
                    "Request completed: "
                    f"{request.method} {request.url} - Status: "
                    f"{response.status_code} - Time: {process_time:.4f}s"
                ),
                extra={
                    "request_id": request_id,
                    "status_code": response.status_code,
                    "process_time": process_time,
                },
            )

            return response

        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"Request failed: {request.method} {request.url} - Error: {e}",
                extra={
                    "request_id": request_id,
                    "process_time": process_time,
                    "error": str(e),
                },
                exc_info=True,
            )
            raise e  # Re-raise to be handled by the global exception handler


class AuthContextMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request.state.user_sub = None

        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
            if token:
                try:
                    payload = decode_token(token=token, expected_type="access")
                    sub = payload.get("sub")
                    if isinstance(sub, str):
                        request.state.user_sub = sub
                except TokenError:
                    request.state.user_sub = None

        return await call_next(request)
