from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass

from fastapi import HTTPException, status

from app.core import settings

_PBKDF2_ITERATIONS = 210_000
_PBKDF2_ALGORITHM = "sha256"

_REFRESH_TOKEN_BYTES = 48


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(_REFRESH_TOKEN_BYTES)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt,
        _PBKDF2_ITERATIONS,
    )
    return "pbkdf2_sha256${}${}${}".format(
        _PBKDF2_ITERATIONS,
        _b64url_encode(salt),
        _b64url_encode(digest),
    )


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations, salt_b64, digest_b64 = password_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations_int = int(iterations)
        salt = _b64url_decode(salt_b64)
        expected_digest = _b64url_decode(digest_b64)
        digest = hashlib.pbkdf2_hmac(
            _PBKDF2_ALGORITHM,
            password.encode("utf-8"),
            salt,
            iterations_int,
        )
        return hmac.compare_digest(digest, expected_digest)
    except (ValueError, TypeError, binascii.Error):
        return False


def create_access_token(
    *,
    subject: str,
    role: str,
    org_id: int | None = None,
    expires_minutes: int | None = None,
) -> str:
    now = int(time.time())
    exp = now + 60 * (expires_minutes or settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    header = {"alg": settings.JWT_ALGORITHM, "typ": "JWT"}
    payload = {"sub": subject, "role": role, "org_id": org_id, "iat": now, "exp": exp}
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    signature = hmac.new(
        settings.JWT_SECRET_KEY.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(signature)}"


@dataclass(frozen=True)
class TokenPayload:
    subject: str
    role: str
    org_id: int | None
    issued_at: int
    expires_at: int


def decode_access_token(token: str) -> TokenPayload:
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        header = json.loads(_b64url_decode(header_b64))
        if header.get("alg") != settings.JWT_ALGORITHM or header.get("typ") != "JWT":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token header",
                headers={"WWW-Authenticate": "Bearer"},
            )
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_signature = hmac.new(
            settings.JWT_SECRET_KEY.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(expected_signature, _b64url_decode(signature_b64)):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token signature",
                headers={"WWW-Authenticate": "Bearer"},
            )

        payload = json.loads(_b64url_decode(payload_b64))
        now = int(time.time())
        exp = int(payload["exp"])
        if exp < now:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        org_raw = payload.get("org_id")
        org_id = int(org_raw) if org_raw is not None else None
        return TokenPayload(
            subject=str(payload["sub"]),
            role=str(payload["role"]),
            org_id=org_id,
            issued_at=int(payload["iat"]),
            expires_at=exp,
        )
    except (ValueError, KeyError, json.JSONDecodeError, TypeError, binascii.Error):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
