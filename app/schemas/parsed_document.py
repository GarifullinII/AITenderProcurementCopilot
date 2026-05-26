from typing import Any, Literal

from pydantic import BaseModel, Field

from app.core.status import ExtractionMethod
from app.schemas.parse_issue import ParseIssue


class SourceReference(BaseModel):
    source_type: Literal["email", "pdf", "xlsx", "unknown"]
    document_id: str | None = None
    filename: str | None = None

    page_number: int | None = None
    sheet_name: str | None = None
    cell: str | None = None
    row_number: int | None = None
    column_name: str | None = None
    column_index: int | None = None
    email_section: Literal["from", "subject", "body", "full_text"] | None = None
    source_section: str | None = None
    chunk_id: str | None = None

    text_preview: str | None = None
    extraction_method: ExtractionMethod = ExtractionMethod.PARSER


class ParsedTableCell(BaseModel):
    value: str | int | float | None
    reference: SourceReference


class ParsedTable(BaseModel):
    name: str | None = None
    sheet_name: str | None = None
    rows: list[dict[str, ParsedTableCell]] = Field(default_factory=list)


class ParsedTextBlock(BaseModel):
    text: str
    reference: SourceReference


class ParsedDocument(BaseModel):
    document_id: str
    source_type: Literal["email", "pdf", "xlsx", "unknown"]
    filename: str | None = None

    raw_text: str = ""
    text_blocks: list[ParsedTextBlock] = Field(default_factory=list)
    tables: list[ParsedTable] = Field(default_factory=list)

    metadata: dict[str, Any] = Field(default_factory=dict)
    parse_status: Literal["parsed", "empty", "failed", "partial"] = "parsed"
    warnings: list[ParseIssue] = Field(default_factory=list)
    errors: list[ParseIssue] = Field(default_factory=list)
