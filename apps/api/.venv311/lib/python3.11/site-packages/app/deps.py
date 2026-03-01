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

    try:
        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience=settings.supabase_jwt_audience,
        )
    except jwt.PyJWTError as exc:
        raise api_error(
            "INVALID_TOKEN",
            "Unable to verify access token.",
            {"reason": str(exc)},
            status_code=UNAUTHORIZED,
        ) from exc

    sub = payload.get("sub")
    if not sub:
        raise api_error(
            "INVALID_TOKEN",
            "Access token missing subject.",
            status_code=UNAUTHORIZED,
        )

    return CurrentUser(user_id=sub, email=payload.get("email"))

