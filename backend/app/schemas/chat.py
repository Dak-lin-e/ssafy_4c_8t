from pydantic import BaseModel, Field

from app.schemas.place import PlaceSummary


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)
    message: str = Field(
        min_length=1,
        max_length=500,
        examples=[
            "광주에서 문화시설과 음식점을 포함한 하루 코스를 추천해줘"
        ],
    )


class ItineraryItem(BaseModel):
    order: int
    time_label: str
    place: PlaceSummary
    reason: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    detected_content_types: list[int]
    detected_area: str | None = None
    itinerary: list[ItineraryItem]
