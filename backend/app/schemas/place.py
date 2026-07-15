from enum import Enum

from pydantic import BaseModel, Field


class ContentTypeCode(str, Enum):
    ATTRACTION = "attraction"
    CULTURE = "culture"
    FESTIVAL = "festival"
    COURSE = "course"
    LEISURE = "leisure"
    ACCOMMODATION = "accommodation"
    SHOPPING = "shopping"
    RESTAURANT = "restaurant"


class PlaceSort(str, Enum):
    LATEST = "latest"
    NAME = "name"


class PlaceSummary(BaseModel):
    # DB가 생기기 전에는 content_id를 임시 기본 식별자로 사용합니다.
    id: str

    content_id: str
    content_type_id: int
    content_type: ContentTypeCode
    content_type_name: str

    title: str
    address: str | None = None

    image_url: str | None = None
    thumbnail_url: str | None = None

    longitude: float | None = None
    latitude: float | None = None

    area_code: str | None = None
    sigungu_code: str | None = None

    source_created_time: str | None = None
    source_modified_time: str | None = None

    # DB가 생긴 후 연결할 값입니다.
    view_count: int = 0
    like_count: int = 0
    average_rating: float = 0.0
    review_count: int = 0

class CategoryCodes(BaseModel):
    cat1: str | None = None
    cat2: str | None = None
    cat3: str | None = None


class ClassificationCodes(BaseModel):
    level1: str | None = None
    level2: str | None = None
    level3: str | None = None


class PlaceDetail(PlaceSummary):
    address1: str | None = None
    address2: str | None = None
    zipcode: str | None = None
    telephone: str | None = None

    map_level: int | None = None

    legal_region_code: str | None = None
    legal_sigungu_code: str | None = None

    category_codes: CategoryCodes
    classification_codes: ClassificationCodes

    copyright_code: str | None = None


class PlaceListResponse(BaseModel):
    page: int
    size: int
    total: int
    total_pages: int
    items: list[PlaceSummary]


class ContentTypeItem(BaseModel):
    id: int
    code: ContentTypeCode
    name: str
    count: int


class ContentTypeListResponse(BaseModel):
    items: list[ContentTypeItem]