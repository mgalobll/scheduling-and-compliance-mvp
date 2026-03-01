from dataclasses import dataclass

import jwt
from fastapi import Depends, Header

from app.config import Settings, get_settings
from app.errors import UNAUTHORIZED, api_error


@dataclass(slots=True)
class CurrentUser:
    user_id: str
    email: str | None


def get_current_user(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> CurrentUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise api_error(
            "AUTH_REQUIRED",
            "Bearer token required.",
            status_code=UNAUTHORIZED,
        )

    token = authorization.replace("Bearer ", "", 1)

    payload = decode_token(token, settings)

    sub = payload.get("sub")
    if not sub:
        raise api_error(
            "INVALID_TOKEN",
            "Access token missing subject.",
            status_code=UNAUTHORIZED,
        )

    return CurrentUser(user_id=sub, email=payload.get("email"))


def decode_token(token: str, settings: Settings) -> dict:
    try:
        if settings.supabase_jwt_secret:
            return jwt.decode(
                token,
                settings.supabase_jwt_secret,
                algorithms=["HS256"],
                audience=settings.supabase_jwt_audience,
            )

        jwk_client = jwt.PyJWKClient(settings.supabase_jwks_url)
        signing_key = jwk_client.get_signing_key_from_jwt(token)
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=settings.supabase_jwt_audience,
        )
    except jwt.PyJWTError as exc:
        raise api_error(
            "INVALID_TOKEN",
            "Unable to verify access token.",
            {"reason": str(exc)},
            status_code=UNAUTHORIZED,
        ) from exc

