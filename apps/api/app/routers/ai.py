"""
AI router — placeholder implementation.

POST /ai/parse-event accepts natural-language text and returns a
structured event object. Full OpenAI integration goes in AIService.
"""

from fastapi import APIRouter, status

from app.core.security import CurrentUser
from app.schemas.common import SuccessResponse
from app.schemas.event import ParsedEventResponse, ParseEventRequest

router = APIRouter()


@router.post(
    "/parse-event",
    response_model=SuccessResponse[ParsedEventResponse],
    status_code=status.HTTP_200_OK,
    summary="Parse natural-language event text via AI",
)
async def parse_event(
    body: ParseEventRequest,
    _user_id: CurrentUser,
) -> SuccessResponse[ParsedEventResponse]:
    """
    Accepts a plain-text description and an optional timezone hint.
    Returns a structured ParsedEventResponse.

    Full implementation will:
    1. Call OpenAI with a strict JSON schema prompt.
    2. Validate the model output with Pydantic.
    3. Apply business rules (duration → end_at, default 60-min window, etc.).
    """
    # TODO: implement AIService.parse_event(body.text, body.timezone)
    raise NotImplementedError("AI parsing not yet implemented")
