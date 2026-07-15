from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)

from app.repositories.json_place_repository import (
    JsonPlaceRepository,
)
from app.schemas.place import (
    ContentTypeListResponse,
    PlaceDetail,
    PlaceListResponse,
    PlaceSort,
)
from app.services.place_service import (
    PlaceService,
)


router = APIRouter(
    prefix="/api/v1/places",
    tags=["장소"],
)


repository = JsonPlaceRepository()
service = PlaceService(repository)


@router.get(
    "",
    response_model=PlaceListResponse,
    summary="장소 목록 조회",
    description=(
        "관광지, 음식점, 숙박 등 "
        "광주·전라권 장소를 검색합니다."
    ),
)
def get_places(
    page: int = Query(
        default=1,
        ge=1,
        description="페이지 번호",
    ),
    size: int = Query(
        default=20,
        ge=1,
        le=100,
        description="페이지당 항목 수",
    ),
    keyword: str | None = Query(
        default=None,
        description="장소명 또는 주소 검색",
    ),
    content_type_id: int | None = Query(
        default=None,
        description=(
            "콘텐츠 유형 ID "
            "12, 14, 15, 25, 28, 32, 38, 39"
        ),
    ),
    area_code: str | None = Query(
        default=None,
        description="지역 코드",
    ),
    sigungu_code: str | None = Query(
        default=None,
        description="시군구 코드",
    ),
    has_image: bool | None = Query(
        default=None,
        description="대표 이미지 존재 여부",
    ),
    sort: PlaceSort = Query(
        default=PlaceSort.LATEST,
        description="정렬 기준",
    ),
):
    try:
        return service.get_places(
            page=page,
            size=size,
            keyword=keyword,
            content_type_id=content_type_id,
            area_code=area_code,
            sigungu_code=sigungu_code,
            has_image=has_image,
            sort=sort,
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error
    
@router.get(
    "/content-types",
    response_model=ContentTypeListResponse,
    summary="콘텐츠 유형 목록 조회",
)
def get_content_types():
    try:
        return service.get_content_types()

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error
    
@router.get(
    "/{content_id}",
    response_model=PlaceDetail,
    summary="장소 상세 조회",
    description=(
        "TourAPI contentid를 기준으로 "
        "장소 상세 정보를 조회합니다."
    ),
)
def get_place_detail(
    content_id: str,
):
    try:
        place = service.get_place_detail(
            content_id
        )

        if place is None:
            raise HTTPException(
                status_code=404,
                detail="장소를 찾을 수 없습니다.",
            )

        return place

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error