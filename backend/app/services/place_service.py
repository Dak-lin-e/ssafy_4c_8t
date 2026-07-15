import math

from app.repositories.json_place_repository import (
    CONTENT_TYPE_MAP,
    JsonPlaceRepository,
)
from app.schemas.place import PlaceSort


class PlaceService:
    def __init__(
        self,
        repository: JsonPlaceRepository,
    ):
        self.repository = repository

    def get_places(
        self,
        page: int,
        size: int,
        keyword: str | None = None,
        content_type_id: int | None = None,
        area_code: str | None = None,
        sigungu_code: str | None = None,
        has_image: bool | None = None,
        sort: PlaceSort = PlaceSort.LATEST,
    ):
        places = self.repository.find_all()

        if keyword:
            normalized_keyword = (
                keyword.strip().lower()
            )

            places = [
                place
                for place in places
                if (
                    normalized_keyword
                    in place["title"].lower()
                    or normalized_keyword
                    in (
                        place["address"]
                        or ""
                    ).lower()
                )
            ]

        if content_type_id is not None:
            places = [
                place
                for place in places
                if (
                    place["content_type_id"]
                    == content_type_id
                )
            ]

        if area_code is not None:
            places = [
                place
                for place in places
                if place["area_code"] == area_code
            ]

        if sigungu_code is not None:
            places = [
                place
                for place in places
                if (
                    place["sigungu_code"]
                    == sigungu_code
                )
            ]

        if has_image is True:
            places = [
                place
                for place in places
                if place["image_url"] is not None
            ]

        elif has_image is False:
            places = [
                place
                for place in places
                if place["image_url"] is None
            ]

        if sort == PlaceSort.NAME:
            places.sort(
                key=lambda place: place["title"]
            )

        else:
            places.sort(
                key=lambda place: (
                    place["source_modified_time"]
                    or ""
                ),
                reverse=True,
            )

        total = len(places)

        total_pages = (
            math.ceil(total / size)
            if total > 0
            else 0
        )

        start = (page - 1) * size
        end = start + size

        items = places[start:end]

        return {
            "page": page,
            "size": size,
            "total": total,
            "total_pages": total_pages,
            "items": items,
        }

    def get_content_types(self):
        counts = (
            self.repository
            .count_by_content_type()
        )

        items = []

        for content_type_id, info in (
            CONTENT_TYPE_MAP.items()
        ):
            items.append(
                {
                    "id": content_type_id,
                    "code": info["code"],
                    "name": info["name"],
                    "count": counts.get(
                        content_type_id,
                        0,
                    ),
                }
            )

        return {
            "items": items
        }
    
    
    def get_place_detail(
        self,
        content_id: str,
    ):
        place = self.repository.find_by_content_id(
            content_id
        )

        if place is None:
            return None

        return place