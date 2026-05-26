from pydantic import BaseModel

from app.core.status import ErrorSeverity, ProcessingStage


class ParseIssue(BaseModel):
    code: str
    message: str
    severity: ErrorSeverity
    stage: ProcessingStage = ProcessingStage.PARSE
    is_retryable: bool = False
