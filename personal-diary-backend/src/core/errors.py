import logging
from typing import Any, Dict, Optional, Union

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.core.config import settings
from src.core.exceptions import AppException

# Setup logger
logger = logging.getLogger(__name__)


class ErrorResponse(BaseModel):
    status: str = "error"
    message: str
    error_code: str
    details: Optional[Dict[str, Any]] = None


def create_error_response(
    status_code: int,
    message: str,
    error_code: str,
    details: Optional[Dict[str, Any]] = None,
) -> JSONResponse:
    content = ErrorResponse(
        message=message,
        error_code=error_code,
        details=details,
    ).model_dump(exclude_none=True)
    
    return JSONResponse(
        status_code=status_code,
        content=content,
    )


def register_exception_handlers(app: FastAPI) -> None:
    
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        logger.error(
            f"AppException: {exc.message}",
            extra={
                "url": str(request.url),
                "error_code": exc.error_code,
                "details": exc.details,
            },
        )
        response = create_error_response(
            status_code=exc.status_code,
            message=exc.message,
            error_code=exc.error_code,
            details=exc.details,
        )
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            www_authenticate = exc.details.get("www_authenticate")
            if isinstance(www_authenticate, str):
                response.headers["WWW-Authenticate"] = www_authenticate
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(
            f"Validation error: {exc.errors()}",
            extra={"url": str(request.url)},
        )
        return create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Validation failed",
            error_code="VALIDATION_ERROR",
            details={"errors": exc.errors()},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        logger.warning(
            f"HTTPException: {exc.detail}",
            extra={"url": str(request.url), "status_code": exc.status_code},
        )
        return create_error_response(
            status_code=exc.status_code,
            message=str(exc.detail),
            error_code=f"HTTP_{exc.status_code}",
        )

    @app.exception_handler(SQLAlchemyError)
    async def database_exception_handler(request: Request, exc: SQLAlchemyError):
        logger.error(
            f"Database error: {str(exc)}",
            exc_info=True,
            extra={"url": str(request.url)},
        )
        message = "Database error occurred"
        if settings.DEBUG:
            message = str(exc)
            
        return create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
            error_code="DATABASE_ERROR",
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.error(
            f"Unhandled exception: {str(exc)}",
            exc_info=True,
            extra={"url": str(request.url)},
        )
        
        message = "An unexpected error occurred"
        details = None
        
        if settings.DEBUG:
            message = str(exc)
            # In debug mode, we might want to expose more details, 
            # but strictly stack traces should go to logs.
        
        return create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
            error_code="INTERNAL_SERVER_ERROR",
            details=details,
        )
