from enum import StrEnum


class RequestStatus(StrEnum):
    UPLOADED = "uploaded"
    PARSED = "parsed"
    EXTRACTED = "extracted"
    RETRIEVED = "retrieved"
    SUPPLIERS_MATCHED = "suppliers_matched"
    QUOTES_RECEIVED = "quotes_received"
    QUOTES_ANALYZED = "quotes_analyzed"
    PRICING_CALCULATED = "pricing_calculated"
    PROPOSAL_DRAFT_READY = "proposal_draft_ready"
    AWAITING_REVIEW = "awaiting_review"
    APPROVED = "approved"
    FAILED = "failed"


class SupplierResponseStatus(StrEnum):
    RECEIVED = "received"
    PARSED = "parsed"
    ANALYZED = "analyzed"
    FAILED = "failed"


class ProcessingStage(StrEnum):
    INGEST = "ingest"
    PARSE = "parse"
    EXTRACT = "extract"
    RETRIEVE = "retrieve"
    SUPPLIER_MATCH = "supplier_match"
    ANALYZE_QUOTES = "analyze_quotes"
    PRICING = "pricing"
    PROPOSAL = "proposal"
    REVIEW = "review"


class ErrorSeverity(StrEnum):
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ExtractionMethod(StrEnum):
    PARSER = "parser"
    OCR = "ocr"
    LLM = "llm"
    RULE = "rule"
    RAG = "rag"
    MANUAL = "manual"