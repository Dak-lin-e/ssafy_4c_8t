import sqlite3
from typing import Any


CONTENT_TYPE_MAP = {
    12: {
        "code": "attraction",
        "name": "관광지",
        "table": "tour-spot",
    },
    14: {
        "code": "culture",
        "name": "문화시설",
        "table": "tour-culture",
    },
    15: {
        "code": "festival",
        "name": "축제공연행사",
        "table": "tour-festival",
    },
    25: {
        "code": "course",
        "name": "여행코스",
        "table": "tour-course",
    },
    28: {
        "code": "leisure",
        "name": "레포츠",
        "table": "tour-sports",
    },
    32: {
        "code": "accommodation",
        "name": "숙박",
        "table": "tour-acommodation",
    },
    38: {
        "code": "shopping",
        "name": "쇼핑",
        "table": "tour-shopping",
    },
    39: {
        "code": "restaurant",
        "name": "음식점",
        "table": "tour-food",
    },
}


def combine_address(
    address1: str | None,
    address2: str | None,
) -> str | None:
    parts = [
        value.strip()
        for value in [address1, address2]
        if value and value.strip()
    ]

    if not parts:
        return None

    return " ".join(parts)


def row_to_place(
    row: sqlite3.Row,
) -> dict[str, Any]:
    content_type_id = int(row["contenttypeid"])
    type_info = CONTENT_TYPE_MAP[content_type_id]

    return {
        "id": str(row["contentid"]),
        "content_id": str(row["contentid"]),
        "content_type_id": content_type_id,
        "content_type": type_info["code"],
        "content_type_name": type_info["name"],
        "title": row["title"],
        "address": combine_address(
            row["addr1"],
            row["addr2"],
        ),
        "address1": row["addr1"],
        "address2": row["addr2"],
        "zipcode": (
            str(row["zipcode"])
            if row["zipcode"] is not None
            else None
        ),
        "telephone": row["tel"],
        "image_url": row["firstimage"],
        "thumbnail_url": row["firstimage2"],
        "longitude": row["mapx"],
        "latitude": row["mapy"],
        "map_level": (
            int(row["mlevel"])
            if row["mlevel"] not in (None, "")
            else None
        ),
        "area_code": (
            str(row["areacode"])
            if row["areacode"] is not None
            else None
        ),
        "sigungu_code": (
            str(row["sigungucode"])
            if row["sigungucode"] is not None
            else None
        ),
        "legal_region_code": (
            str(row["lDongRegnCd"])
            if row["lDongRegnCd"] is not None
            else None
        ),
        "legal_sigungu_code": (
            str(row["lDongSignguCd"])
            if row["lDongSignguCd"] is not None
            else None
        ),
        "category_codes": {
            "cat1": row["cat1"],
            "cat2": row["cat2"],
            "cat3": row["cat3"],
        },
        "classification_codes": {
            "level1": row["lclsSystm1"],
            "level2": row["lclsSystm2"],
            "level3": row["lclsSystm3"],
        },
        "copyright_code": row["cpyrhtDivCd"],
        "source_created_time": (
            str(row["createdtime"])
            if row["createdtime"] is not None
            else None
        ),
        "source_modified_time": (
            str(row["modifiedtime"])
            if row["modifiedtime"] is not None
            else None
        ),
        "view_count": 0,
        "like_count": 0,
        "average_rating": 0.0,
        "review_count": 0,
    }

class DatabasePlaceRepository:
    def __init__(
        self,
        connection: sqlite3.Connection,
    ):
        self.connection = connection

    def _with_review_stats(self, place: dict[str, Any]) -> dict[str, Any]:
        """Attach persisted review summary to list and detail responses."""
        row = self.connection.execute(
            """SELECT COUNT(*) AS review_count, COALESCE(AVG(rating), 0) AS average_rating
               FROM Review
               WHERE content_id = ? OR (content_id IS NULL AND tour_title = ?)""",
            (place["content_id"], place["title"]),
        ).fetchone()
        place["review_count"] = int(row["review_count"])
        place["average_rating"] = round(float(row["average_rating"]), 1)
        return place

    def find_all(
        self,
    ) -> list[dict[str, Any]]:
        places: list[dict[str, Any]] = []

        for info in CONTENT_TYPE_MAP.values():
            table_name = info["table"]

            rows = self.connection.execute(
                f'SELECT * FROM "{table_name}"'
            ).fetchall()

            places.extend(
                self._with_review_stats(row_to_place(row))
                for row in rows
            )

        return places

    def find_by_content_id(
        self,
        content_id: str,
    ) -> dict[str, Any] | None:
        for info in CONTENT_TYPE_MAP.values():
            table_name = info["table"]

            row = self.connection.execute(
                f'''
                SELECT *
                FROM "{table_name}"
                WHERE contentid = ?
                LIMIT 1
                ''',
                (content_id,),
            ).fetchone()

            if row is not None:
                return self._with_review_stats(row_to_place(row))

        return None

    def count_by_content_type(
        self,
    ) -> dict[int, int]:
        counts: dict[int, int] = {}

        for content_type_id, info in (
            CONTENT_TYPE_MAP.items()
        ):
            table_name = info["table"]

            row = self.connection.execute(
                f'''
                SELECT COUNT(*) AS count
                FROM "{table_name}"
                '''
            ).fetchone()

            counts[content_type_id] = row["count"]

        return counts
