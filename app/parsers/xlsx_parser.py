from pathlib import Path

from openpyxl import load_workbook

from app.core.status import ErrorSeverity
from app.parsers.base import BaseParser
from app.schemas.parse_issue import ParseIssue
from app.schemas.parsed_document import (
    ParsedDocument,
    ParsedTextBlock,
    ParsedTable,
    ParsedTableCell,
    SourceReference,
)


class XlsxParser(BaseParser):
    @staticmethod
    def _normalize_headers(first_row, warnings: list[ParseIssue]) -> list[str]:
        seen_headers: dict[str, int] = {}
        normalized_headers = []

        for index, cell in enumerate(first_row, start=1):
            header = str(cell.value).strip() if cell.value is not None else ""

            if not header:
                header = f"column_{index}"
                warnings.append(
                    ParseIssue(
                        code="blank_header",
                        message=f"Blank header in column {index}; generated '{header}'",
                        severity=ErrorSeverity.WARNING,
                    )
                )

            duplicate_count = seen_headers.get(header, 0)
            seen_headers[header] = duplicate_count + 1

            if duplicate_count:
                unique_header = f"{header}_{duplicate_count + 1}"
                warnings.append(
                    ParseIssue(
                        code="duplicate_header",
                        message=(
                            f"Duplicate header '{header}' in column {index}; "
                            f"renamed to '{unique_header}'"
                        ),
                        severity=ErrorSeverity.WARNING,
                    )
                )
                header = unique_header

            normalized_headers.append(header)

        return normalized_headers

    def parse(self, path: Path, document_id: str) -> ParsedDocument:
        tables = []
        text_blocks = []
        raw_parts = []
        warnings = []

        try:
            workbook = load_workbook(path, data_only=True)

            for sheet in workbook.worksheets:
                rows = list(sheet.iter_rows())
                if not rows:
                    warnings.append(
                        ParseIssue(
                            code="empty_sheet",
                            message=f"Sheet '{sheet.title}' is empty",
                            severity=ErrorSeverity.WARNING,
                        )
                    )
                    continue

                first_row = rows[0]
                headers = self._normalize_headers(first_row, warnings)

                parsed_rows = []

                for row in rows[1:]:
                    row_data = {}
                    row_values = []

                    for column_index, (header, cell) in enumerate(zip(headers, row), start=1):
                        value = cell.value

                        ref = SourceReference(
                            source_type="xlsx",
                            document_id=document_id,
                            filename=path.name,
                            sheet_name=sheet.title,
                            cell=cell.coordinate,
                            row_number=cell.row,
                            column_name=header,
                            column_index=column_index,
                            text_preview=str(value) if value is not None else None,
                        )

                        row_data[header] = ParsedTableCell(
                            value=value,
                            reference=ref,
                        )
                        if value is not None:
                            row_values.append(f"{header}: {value}")

                    if any(cell.value is not None for cell in row_data.values()):
                        parsed_rows.append(row_data)
                        text_blocks.append(
                            ParsedTextBlock(
                                text=" | ".join(row_values),
                                reference=SourceReference(
                                    source_type="xlsx",
                                    document_id=document_id,
                                    filename=path.name,
                                    sheet_name=sheet.title,
                                    row_number=row[0].row,
                                    source_section=f"sheet:{sheet.title}:row:{row[0].row}",
                                    text_preview=" | ".join(row_values)[:300],
                                ),
                            )
                        )

                tables.append(
                    ParsedTable(
                        name=sheet.title,
                        sheet_name=sheet.title,
                        rows=parsed_rows,
                    )
                )

                raw_parts.append(f"Sheet: {sheet.title}")
                for parsed_row in parsed_rows:
                    values = [
                        str(cell.value)
                        for cell in parsed_row.values()
                        if cell.value is not None
                    ]
                    raw_parts.append(" | ".join(values))

            return ParsedDocument(
                document_id=document_id,
                source_type="xlsx",
                filename=path.name,
                raw_text="\n".join(raw_parts),
                text_blocks=text_blocks,
                tables=tables,
                metadata={
                    "sheets": workbook.sheetnames,
                    "sheets_count": len(workbook.sheetnames),
                },
                parse_status=(
                    "partial"
                    if tables and warnings
                    else "parsed" if tables else "empty"
                ),
                warnings=warnings,
            )

        except Exception as e:
            return ParsedDocument(
                document_id=document_id,
                source_type="xlsx",
                filename=path.name,
                parse_status="failed",
                errors=[
                    ParseIssue(
                        code="xlsx_parse_failed",
                        message=str(e),
                        severity=ErrorSeverity.ERROR,
                        is_retryable=True,
                    )
                ],
            )
