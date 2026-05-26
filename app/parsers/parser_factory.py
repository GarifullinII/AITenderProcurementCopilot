from pathlib import Path

from app.parsers.email_parser import EmailParser
from app.parsers.pdf_parser import PdfParser
from app.parsers.xlsx_parser import XlsxParser


def detect_source_type(path: Path) -> str:
    suffix = path.suffix.lower()

    if suffix in {".txt", ".eml"}:
        return "email"

    if suffix == ".pdf":
        return "pdf"

    if suffix == ".xlsx":
        return "xlsx"

    return "unknown"


def get_parser(path: Path):
    source_type = detect_source_type(path)

    if source_type == "email":
        return EmailParser()

    if source_type == "pdf":
        return PdfParser()

    if source_type == "xlsx":
        return XlsxParser()

    raise ValueError(f"Unsupported file type: {path.suffix.lower() or '<no extension>'}")
