from pydantic import BaseModel


class ErrorPayload(BaseModel):
    code: str
    message: str
    details: dict = {}


class ErrorResponse(BaseModel):
    error: ErrorPayload

