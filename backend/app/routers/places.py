import sqlite3

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from app.repositories.database_place_repository import (
    DatabasePlaceRepository,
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
from database.connection import get_db



router = APIRouter(
    prefix="/api/v1/places",
    tags=["장소"],
)



@router.get(
    "",
    response_model=PlaceListResponse,
    summary="장소 목록 조회",
    description=(
        "관광지, 음식점, 숙박 등 "
        "광주·전라권 장소를 조회합니다."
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
        description="콘텐츠 유형 ID",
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
    db: sqlite3.Connection = Depends(get_db),
):
    repository = DatabasePlaceRepository(db)
    service = PlaceService(repository)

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

@router.get(
    "/content-types",
    response_model=ContentTypeListResponse,
    summary="콘텐츠 유형 목록 조회",
)
def get_content_types(
    db: sqlite3.Connection = Depends(get_db),
):
    repository = DatabasePlaceRepository(db)
    service = PlaceService(repository)

    return service.get_content_types()


@router.get(
    "/{content_id}",
    response_model=PlaceDetail,
    summary="장소 상세 조회",
)
def get_place_detail(
    content_id: str,
    db: sqlite3.Connection = Depends(get_db),
):
    repository = DatabasePlaceRepository(db)
    service = PlaceService(repository)

    place = service.get_place_detail(
        content_id
    )

    if place is None:
        raise HTTPException(
            status_code=404,
            detail="장소를 찾을 수 없습니다.",
        )

    return place