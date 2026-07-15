from pydantic import BaseModel, ConfigDict, Field


class ORMBaseModel(BaseModel):
    """
    SQLAlchemy 객체를 Pydantic 응답으로 변환할 수 있게 하는
    공통 부모 스키마입니다.
    """

    model_config = ConfigDict(
        from_attributes=True
    )


class PaginationParams(BaseModel):
    page: int = Field(
        default=1,
        ge=1,
        description="페이지 번호",
    )

    size: int = Field(
        default=20,
        ge=1,
        le=100,
        description="페이지당 항목 수",
    )