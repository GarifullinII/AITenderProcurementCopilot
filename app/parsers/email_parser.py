from pathlib import Path

from app.parsers.base import BaseParser
from app.schemas.parse_issue import ParseIssue
from app.schemas.parsed_document import ParsedDocument, ParsedTextBlock, SourceReference
from app.core.status import ErrorSeverity


class EmailParser(BaseParser):
    def parse(self, path: Path, document_id: str) -> ParsedDocument:
        text = path.read_text(encoding="utf-8").strip()

        if not text:
            return ParsedDocument(
                document_id=document_id,
                source_type="email",
                filename=path.name,
                parse_status="empty",
                warnings=[
                    ParseIssue(
                        code="empty_email",
                        message="Email file is empty",
                        severity=ErrorSeverity.WARNING,
                    )
                ],
            )

        lines = text.splitlines()
        from_line = next((line for line in lines if line.lower().startswith("from:")), "")
        subject_line = next((line for line in lines if line.lower().startswith("subject:")), "")
        from_value = from_line.split(":", 1)[1].strip() if ":" in from_line else None
        subject_value = subject_line.split(":", 1)[1].strip() if ":" in subject_line else None

        body_lines = []
        body_started = False
        for line in lines:
            if body_started:
                body_lines.append(line)
                continue
            if not line.strip():
                body_started = True

        body_text = "\n".join(body_lines).strip() or text

        full_ref = SourceReference(
            source_type="email",
            document_id=document_id,
            filename=path.name,
            text_preview=text[:300],
            email_section="full_text",
        )

        text_blocks = [
            ParsedTextBlock(
                text=text,
                reference=full_ref,
            )
        ]

        if from_value:
            text_blocks.append(
                ParsedTextBlock(
                    text=from_value,
                    reference=SourceReference(
                        source_type="email",
                        document_id=document_id,
                        filename=path.name,
                        text_preview=from_value[:300],
                        email_section="from",
                    ),
                )
            )

        if subject_value:
            text_blocks.append(
                ParsedTextBlock(
                    text=subject_value,
                    reference=SourceReference(
                        source_type="email",
                        document_id=document_id,
                        filename=path.name,
                        text_preview=subject_value[:300],
                        email_section="subject",
                    ),
                )
            )

        text_blocks.append(
            ParsedTextBlock(
                text=body_text,
                reference=SourceReference(
                    source_type="email",
                    document_id=document_id,
                    filename=path.name,
                    text_preview=body_text[:300],
                    email_section="body",
                ),
            )
        )

        return ParsedDocument(
            document_id=document_id,
            source_type="email",
            filename=path.name,
            raw_text=text,
            text_blocks=text_blocks,
            metadata={
                "length": len(text),
                "from": from_value,
                "subject": subject_value,
                "body": body_text,
            },
            parse_status="parsed",
        )
