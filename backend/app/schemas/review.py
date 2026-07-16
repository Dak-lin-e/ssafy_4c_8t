from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMBaseModel


class ReviewCreate(BaseModel):
    nickname: str = Field(
        default="익명",
        min_length=1,
        max_length=20,
    )

    password: str = Field(
        min_length=4,
        max_length=30,
    )

    content: str = Field(
        min_length=1,
        max_length=2000,
    )

    rating: int = Field(
        ge=1,
        le=5,
    )


class ReviewUpdate(BaseModel):
    password: str = Field(
        min_length=4,
        max_length=30,
    )

    content: str = Field(
        min_length=1,
        max_length=2000,
    )

    rating: int = Field(
        ge=1,
        le=5,
    )


class ReviewDelete(BaseModel):
    password: str = Field(
        min_length=4,
        max_length=30,
    )


class ReviewResponse(ORMBaseModel):
    id: int
    place_id: str
    nickname: str
    content: str
    rating: int
    created_at: datetime
    updated_at: datetime | None = None
    like_count: int = 0
    liked: bool = False


class ReviewListResponse(BaseModel):
    place_id: str
    average_rating: float
    review_count: int
    items: list[ReviewResponse]
