from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ErrorDetail(BaseModel):
    message: str
    field: str | None = None


class SuccessResponse(BaseModel, Generic[T]):
    data: T
    error: None = None
    meta: dict[str, Any] = {}


class ErrorResponse(BaseModel):
    data: None = None
    error: ErrorDetail
    meta: dict[str, Any] = {}
