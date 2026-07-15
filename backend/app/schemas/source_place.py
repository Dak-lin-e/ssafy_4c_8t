from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class SourcePlaceItem(BaseModel):
    """
    TourAPI 원본 JSON의 items 한 건을 검증하는 스키마입니다.
    alias를 사용해 원본 필드명은 유지하면서
    Python 코드에서는 읽기 좋은 이름을 사용합니다.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        extra="ignore",
    )

    content_id: str = Field(alias="contentid")
    content_type_id: str = Field(alias="contenttypeid")

    title: str

    address1: str | None = Field(
        default=None,
        alias="addr1",
    )
    address2: str | None = Field(
        default=None,
        alias="addr2",
    )

    zipcode: str | None = None
    telephone: str | None = Field(
        default=None,
        alias="tel",
    )

    longitude: float | None = Field(
        default=None,
        alias="mapx",
    )
    latitude: float | None = Field(
        default=None,
        alias="mapy",
    )
    map_level: int | None = Field(
        default=None,
        alias="mlevel",
    )

    area_code: str | None = Field(
        default=None,
        alias="areacode",
    )
    sigungu_code: str | None = Field(
        default=None,
        alias="sigungucode",
    )

    legal_region_code: str | None = Field(
        default=None,
        alias="lDongRegnCd",
    )
    legal_sigungu_code: str | None = Field(
        default=None,
        alias="lDongSignguCd",
    )

    category1: str | None = Field(
        default=None,
        alias="cat1",
    )
    category2: str | None = Field(
        default=None,
        alias="cat2",
    )
    category3: str | None = Field(
        default=None,
        alias="cat3",
    )

    classification1: str | None = Field(
        default=None,
        alias="lclsSystm1",
    )
    classification2: str | None = Field(
        default=None,
        alias="lclsSystm2",
    )
    classification3: str | None = Field(
        default=None,
        alias="lclsSystm3",
    )

    image_url: str | None = Field(
        default=None,
        alias="firstimage",
    )
    thumbnail_url: str | None = Field(
        default=None,
        alias="firstimage2",
    )

    copyright_code: str | None = Field(
        default=None,
        alias="cpyrhtDivCd",
    )

    source_created_time: str | None = Field(
        default=None,
        alias="createdtime",
    )
    source_modified_time: str | None = Field(
        default=None,
        alias="modifiedtime",
    )

    @field_validator(
        "address1",
        "address2",
        "zipcode",
        "telephone",
        "area_code",
        "sigungu_code",
        "legal_region_code",
        "legal_sigungu_code",
        "category1",
        "category2",
        "category3",
        "classification1",
        "classification2",
        "classification3",
        "image_url",
        "thumbnail_url",
        "copyright_code",
        "source_created_time",
        "source_modified_time",
        mode="before",
    )
    @classmethod
    def empty_string_to_none(cls, value):
        if value == "":
            return None

        return value

    @field_validator(
        "longitude",
        "latitude",
        mode="before",
    )
    @classmethod
    def parse_float(cls, value):
        if value in ("", None):
            return None

        return float(value)

    @field_validator(
        "map_level",
        mode="before",
    )
    @classmethod
    def parse_integer(cls, value):
        if value in ("", None):
            return None

        return int(value)


class SourcePlaceFile(BaseModel):
    region: str
    content_type: str = Field(alias="contentType")
    content_type_id: int = Field(alias="contentTypeId")
    total: int
    items: list[SourcePlaceItem]