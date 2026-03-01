from fastapi import HTTPException, status


def api_error(code: str, message: str, details: dict | None = None, status_code: int = 400) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
            }
        },
    )


NOT_FOUND = status.HTTP_404_NOT_FOUND
FORBIDDEN = status.HTTP_403_FORBIDDEN
UNAUTHORIZED = status.HTTP_401_UNAUTHORIZED

