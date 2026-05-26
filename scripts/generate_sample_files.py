from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook


ROOT_DIR = Path(__file__).resolve().parents[1]
SAMPLES_DIR = ROOT_DIR / "data" / "samples"


def _escape_pdf_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_simple_pdf(lines: list[str]) -> bytes:
    text_commands = ["BT", "/F1 12 Tf", "14 TL", "50 750 Td"]
    for index, line in enumerate(lines):
        escaped_line = _escape_pdf_text(line)
        if index == 0:
            text_commands.append(f"({escaped_line}) Tj")
        else:
            text_commands.append(f"T* ({escaped_line}) Tj")
    text_commands.append("ET")
    stream = "\n".join(text_commands).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>"
        ),
        (
            f"<< /Length {len(stream)} >>\n".encode("ascii")
            + b"stream\n"
            + stream
            + b"\nendstream"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_start = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        (
            f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n{xref_start}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(pdf)


def _create_email_sample(path: Path) -> None:
    content = """From: client@example.com
Subject: Запрос КП на поставку оборудования

Добрый день!

Просим подготовить коммерческое предложение на поставку следующих позиций:

1. Насос Grundfos CR 10-4 — 3 шт.
2. Частотный преобразователь ABB ACS580 — 2 шт.

Срок поставки желательно не более 21 дня.
Просим указать цену, сроки и условия оплаты.

С уважением,
Иван Петров
"""
    path.write_text(content, encoding="utf-8")


def _create_pdf_sample(path: Path) -> None:
    lines = [
        "Technical request for procurement",
        "Pump Grundfos CR 10-4, quantity 3 units",
        "ABB ACS580 drive, quantity 2 units",
        "Required delivery time: 21 days",
    ]
    path.write_bytes(_build_simple_pdf(lines))


def _create_xlsx_sample(path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Items"
    sheet.append(["Item Name", "Qty", "Qty", None, "Required Deadline"])
    sheet.append(["Grundfos CR 10-4", 3, 3, "pcs", "2026-06-15"])
    sheet.append(["ABB ACS580", 2, 2, "pcs", "2026-06-15"])

    notes_sheet = workbook.create_sheet("Notes")
    notes_sheet.append(["Comment"])
    notes_sheet.append(["Priority request from industrial client"])

    workbook.save(path)


def _create_broken_xlsx_sample(path: Path) -> None:
    path.write_text("this is not a real xlsx file", encoding="utf-8")


def ensure_sample_files() -> None:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    files_to_create = {
        SAMPLES_DIR / "request_email.txt": _create_email_sample,
        SAMPLES_DIR / "request.pdf": _create_pdf_sample,
        SAMPLES_DIR / "request.xlsx": _create_xlsx_sample,
        SAMPLES_DIR / "broken_file.xlsx": _create_broken_xlsx_sample,
    }

    for path, builder in files_to_create.items():
        if not path.exists():
            builder(path)


if __name__ == "__main__":
    ensure_sample_files()
