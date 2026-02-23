from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ErrorDetail(BaseModel):
    message: str
    code: str = "ERROR"
    # Present only on validation errors — list of per-field details.
    fields: Optional[List[Dict[str, str]]] = None


class SuccessResponse(BaseModel, Generic[T]):
    data: T
    error: None = None
    meta: Dict[str, Any] = {}


class ErrorResponse(BaseModel):
    data: None = None
    error: ErrorDetail
    meta: None = None
