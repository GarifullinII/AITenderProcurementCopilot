from pathlib import Path
from uuid import uuid4

from app.core.status import ErrorSeverity
from app.parsers.parser_factory import detect_source_type, get_parser
from app.schemas.parse_issue import ParseIssue
from app.schemas.parsed_document import ParsedDocument


class ParseService:
    def parse_file(self, path: Path) -> ParsedDocument:
        document_id = f"doc_{uuid4().hex[:8]}"
        source_type = detect_source_type(path)

        if not path.exists():
            return ParsedDocument(
                document_id=document_id,
                source_type=source_type,
                filename=path.name,
                parse_status="failed",
                errors=[
                    ParseIssue(
                        code="file_not_found",
                        message=f"File not found: {path}",
                        severity=ErrorSeverity.ERROR,
                        is_retryable=False,
                    )
                ],
            )

        try:
            parser = get_parser(path)
            return parser.parse(path, document_id=document_id)

        except Exception as e:
            return ParsedDocument(
                document_id=document_id,
                source_type=source_type,
                filename=path.name,
                parse_status="failed",
                errors=[
                    ParseIssue(
                        code="parser_resolution_failed",
                        message=str(e),
                        severity=ErrorSeverity.ERROR,
                        is_retryable=False,
                    )
                ],
            )
