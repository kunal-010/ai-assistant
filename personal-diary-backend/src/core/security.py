import base64
import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext

from src.core.config import settings

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


class TokenError(ValueError):
    pass


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    try:
        return base64.urlsafe_b64decode((data + padding).encode("ascii"))
    except (ValueError, UnicodeEncodeError) as exc:
        raise TokenError("Malformed token encoding") from exc


def _json_dumps(data: dict[str, Any]) -> bytes:
    return json.dumps(data, separators=(",", ":"), sort_keys=True).encode("utf-8")


def _sign(message: bytes) -> bytes:
    secret = settings.JWT_SECRET_KEY.encode("utf-8")
    return hmac.new(secret, message, hashlib.sha256).digest()


def _encode_jwt(payload: dict[str, Any]) -> str:
    header = {"alg": settings.JWT_ALGORITHM, "typ": "JWT"}
    encoded_header = _b64url_encode(_json_dumps(header))
    encoded_payload = _b64url_encode(_json_dumps(payload))
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = _b64url_encode(_sign(signing_input))
    return f"{encoded_header}.{encoded_payload}.{signature}"


def _decode_jwt(token: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise TokenError("Malformed token")

    encoded_header, encoded_payload, encoded_signature = parts
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")

    expected_signature = _sign(signing_input)
    token_signature = _b64url_decode(encoded_signature)
    if not hmac.compare_digest(token_signature, expected_signature):
        raise TokenError("Invalid token signature")

    try:
        header = json.loads(_b64url_decode(encoded_header).decode("utf-8"))
        payload = json.loads(_b64url_decode(encoded_payload).decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TokenError("Malformed token payload") from exc

    if header.get("alg") != settings.JWT_ALGORITHM:
        raise TokenError("Unsupported token algorithm")
    if not isinstance(payload, dict):
        raise TokenError("Malformed token payload")

    return payload


def _create_token(sub: str, token_type: str, expires_delta: timedelta) -> str:
    exp = int((datetime.now(timezone.utc) + expires_delta).timestamp())
    payload: dict[str, Any] = {"sub": sub, "type": token_type, "exp": exp}
    return _encode_jwt(payload)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(sub: str) -> str:
    return _create_token(
        sub=sub,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(sub: str) -> str:
    return _create_token(
        sub=sub,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    payload = _decode_jwt(token)

    token_type = payload.get("type")
    if token_type != expected_type:
        raise TokenError("Invalid token type")

    sub = payload.get("sub")
    if not isinstance(sub, str) or not sub:
        raise TokenError("Invalid token subject")

    exp = payload.get("exp")
    if not isinstance(exp, int):
        raise TokenError("Invalid token expiration")
    now = int(datetime.now(timezone.utc).timestamp())
    if exp < now:
        raise TokenError("Token expired")

    return payload
