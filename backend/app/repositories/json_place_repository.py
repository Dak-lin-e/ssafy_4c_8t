import json
from pathlib import Path
from typing import Any

from app.schemas.place import ContentTypeCode


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIRECTORY = BASE_DIR / "data"


CONTENT_TYPE_MAP = {
    12: {
        "code": ContentTypeCode.ATTRACTION,
        "name": "관광지",
    },
    14: {
        "code": ContentTypeCode.CULTURE,
        "name": "문화시설",
    },
    15: {
        "code": ContentTypeCode.FESTIVAL,
        "name": "축제공연행사",
    },
    25: {
        "code": ContentTypeCode.COURSE,
        "name": "여행코스",
    },
    28: {
        "code": ContentTypeCode.LEISURE,
        "name": "레포츠",
    },
    32: {
        "code": ContentTypeCode.ACCOMMODATION,
        "name": "숙박",
    },
    38: {
        "code": ContentTypeCode.SHOPPING,
        "name": "쇼핑",
    },
    39: {
        "code": ContentTypeCode.RESTAURANT,
        "name": "음식점",
    },
}

def empty_to_none(value: Any):
    """
    JSON의 빈 문자열을 Python의 None으로 바꿉니다.
    """

    if value is None:
        return None

    if isinstance(value, str) and value.strip() == "":
        return None

    return value


def to_float(value: Any):
    """
    mapx, mapy 문자열을 float로 바꿉니다.
    변환할 수 없으면 None을 반환합니다.
    """

    if value in (None, ""):
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def combine_address(
    address1: str | None,
    address2: str | None,
):
    """
    기본 주소와 상세 주소를 하나의 문자열로 합칩니다.
    원본 필드 자체는 수정하지 않습니다.
    """

    parts = [
        value.strip()
        for value in [address1, address2]
        if value and value.strip()
    ]

    if not parts:
        return None

    return " ".join(parts)

def convert_item(
    item: dict,
    file_content_type_id: int,
):
    raw_content_type_id = item.get(
        "contenttypeid",
        file_content_type_id,
    )

    try:
        content_type_id = int(raw_content_type_id)
    except (TypeError, ValueError):
        return None

    content_type_info = CONTENT_TYPE_MAP.get(
        content_type_id
    )

    if content_type_info is None:
        return None

    address1 = empty_to_none(
        item.get("addr1")
    )
    address2 = empty_to_none(
        item.get("addr2")
    )

    content_id = str(
        item.get("contentid", "")
    ).strip()

    title = str(
        item.get("title", "")
    ).strip()

    if not content_id or not title:
        return None

    map_level = None
    raw_map_level = item.get("mlevel")

    if raw_map_level not in (None, ""):
        try:
            map_level = int(raw_map_level)
        except (TypeError, ValueError):
            map_level = None

    return {
        "id": content_id,
        "content_id": content_id,
        "content_type_id": content_type_id,
        "content_type": content_type_info["code"],
        "content_type_name": content_type_info["name"],
        "title": title,

        "address": combine_address(
            address1,
            address2,
        ),
        "address1": address1,
        "address2": address2,

        "zipcode": empty_to_none(
            item.get("zipcode")
        ),
        "telephone": empty_to_none(
            item.get("tel")
        ),

        "image_url": empty_to_none(
            item.get("firstimage")
        ),
        "thumbnail_url": empty_to_none(
            item.get("firstimage2")
        ),

        "longitude": to_float(
            item.get("mapx")
        ),
        "latitude": to_float(
            item.get("mapy")
        ),
        "map_level": map_level,

        "area_code": empty_to_none(
            item.get("areacode")
        ),
        "sigungu_code": empty_to_none(
            item.get("sigungucode")
        ),

        "legal_region_code": empty_to_none(
            item.get("lDongRegnCd")
        ),
        "legal_sigungu_code": empty_to_none(
            item.get("lDongSignguCd")
        ),

        "category_codes": {
            "cat1": empty_to_none(
                item.get("cat1")
            ),
            "cat2": empty_to_none(
                item.get("cat2")
            ),
            "cat3": empty_to_none(
                item.get("cat3")
            ),
        },

        "classification_codes": {
            "level1": empty_to_none(
                item.get("lclsSystm1")
            ),
            "level2": empty_to_none(
                item.get("lclsSystm2")
            ),
            "level3": empty_to_none(
                item.get("lclsSystm3")
            ),
        },

        "copyright_code": empty_to_none(
            item.get("cpyrhtDivCd")
        ),

        "source_created_time": empty_to_none(
            item.get("createdtime")
        ),
        "source_modified_time": empty_to_none(
            item.get("modifiedtime")
        ),

        "view_count": 0,
        "like_count": 0,
        "average_rating": 0.0,
        "review_count": 0,
    }

class JsonPlaceRepository:
    """
    backend/data의 JSON 파일을 읽고
    장소 목록을 제공하는 임시 Repository입니다.

    나중에 DB가 완성되면 이 클래스를
    DatabasePlaceRepository로 교체할 수 있습니다.
    """

    def __init__(self):
        self._places: list[dict] = []
        self._loaded = False

    def _load_all_files(self):
        if self._loaded:
            return

        if not DATA_DIRECTORY.exists():
            raise FileNotFoundError(
                f"data 폴더를 찾을 수 없습니다: "
                f"{DATA_DIRECTORY}"
            )

        json_files = sorted(
            DATA_DIRECTORY.glob("*.json")
        )

        if not json_files:
            raise FileNotFoundError(
                f"JSON 파일을 찾을 수 없습니다: "
                f"{DATA_DIRECTORY}"
            )

        places: list[dict] = []

        for file_path in json_files:
            with file_path.open(
                "r",
                encoding="utf-8-sig",
            ) as file:
                raw_data = json.load(file)

            file_content_type_id = int(
                raw_data.get(
                    "contentTypeId",
                    0,
                )
            )

            items = raw_data.get(
                "items",
                [],
            )

            if not isinstance(items, list):
                continue

            for item in items:
                converted = convert_item(
                    item=item,
                    file_content_type_id=(
                        file_content_type_id
                    ),
                )

                if converted is not None:
                    places.append(converted)

        self._places = places
        self._loaded = True

        print(
            f"[JsonPlaceRepository] "
            f"{len(self._places)}개 장소 로딩 완료"
        )

    def find_all(self) -> list[dict]:
        self._load_all_files()

        # 원본 목록이 외부에서 수정되지 않도록 복사본 반환
        return self._places.copy()

    def find_by_content_id(
        self,
        content_id: str,
    ) -> dict | None:
        self._load_all_files()

        for place in self._places:
            if place["content_id"] == content_id:
                return place.copy()

        return None

    def count_by_content_type(self) -> dict[int, int]:
        self._load_all_files()

        result: dict[int, int] = {}

        for place in self._places:
            content_type_id = place[
                "content_type_id"
            ]

            result[content_type_id] = (
                result.get(content_type_id, 0)
                + 1
            )

        return result