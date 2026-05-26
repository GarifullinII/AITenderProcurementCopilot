from pathlib import Path

from pypdf import PdfReader

from app.core.status import ErrorSeverity
from app.parsers.base import BaseParser
from app.schemas.parse_issue import ParseIssue
from app.schemas.parsed_document import ParsedDocument, ParsedTextBlock, SourceReference


class PdfParser(BaseParser):
    def parse(self, path: Path, document_id: str) -> ParsedDocument:
        text_blocks = []
        warnings = []

        try:
            reader = PdfReader(str(path))

            for index, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""

                if not page_text.strip():
                    warnings.append(
                        ParseIssue(
                            code="page_without_text",
                            message=f"Page {index} has no extractable text",
                            severity=ErrorSeverity.WARNING,
                        )
                    )
                    continue

                ref = SourceReference(
                    source_type="pdf",
                    document_id=document_id,
                    filename=path.name,
                    page_number=index,
                    text_preview=page_text[:300],
                    source_section=f"page_{index}",
                )

                text_blocks.append(
                    ParsedTextBlock(
                        text=page_text,
                        reference=ref,
                    )
                )

            raw_text = "\n\n".join(block.text for block in text_blocks)

            return ParsedDocument(
                document_id=document_id,
                source_type="pdf",
                filename=path.name,
                raw_text=raw_text,
                text_blocks=text_blocks,
                metadata={
                    "pages_count": len(reader.pages),
                },
                parse_status=(
                    "partial"
                    if text_blocks and warnings
                    else "parsed" if text_blocks else "empty"
                ),
                warnings=warnings,
            )

        except Exception as e:
            return ParsedDocument(
                document_id=document_id,
                source_type="pdf",
                filename=path.name,
                parse_status="failed",
                errors=[
                    ParseIssue(
                        code="pdf_parse_failed",
                        message=str(e),
                        severity=ErrorSeverity.ERROR,
                        is_retryable=True,
                    )
                ],
            )
