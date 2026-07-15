import json
from pathlib import Path

from pydantic import ValidationError

from app.schemas.source_place import SourcePlaceFile


DATA_DIRECTORY = Path("data")


def validate_file(file_path: Path):
    with file_path.open(
        "r",
        encoding="utf-8-sig",
    ) as file:
        raw_data = json.load(file)

    try:
        parsed = SourcePlaceFile.model_validate(
            raw_data
        )

        print(
            f"[성공] {file_path.name}: "
            f"{len(parsed.items)}건"
        )

        if parsed.total != len(parsed.items):
            print(
                f"  [경고] total={parsed.total}, "
                f"실제 items={len(parsed.items)}"
            )

    except ValidationError as error:
        print(f"[실패] {file_path.name}")
        print(error)


def main():
    json_files = sorted(
        DATA_DIRECTORY.glob("*.json")
    )

    for file_path in json_files:
        validate_file(file_path)


if __name__ == "__main__":
    main()