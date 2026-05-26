import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.parse_service import ParseService
from scripts.generate_sample_files import ensure_sample_files


def main():
    ensure_sample_files()
    service = ParseService()

    sample_paths = [
        Path("data/samples/request_email.txt"),
        Path("data/samples/request.pdf"),
        Path("data/samples/request.xlsx"),
        Path("data/samples/broken_file.xlsx"),
    ]

    results = []

    for path in sample_paths:
        result = service.parse_file(path)
        results.append(result.model_dump())

        output_path = Path("data/parsed") / f"{path.stem}.parsed.json"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_text(
            json.dumps(result.model_dump(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        print(f"{path.name}: {result.parse_status}")

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
