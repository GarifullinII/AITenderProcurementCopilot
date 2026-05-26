from abc import ABC, abstractmethod
from pathlib import Path
from app.schemas.parsed_document import ParsedDocument


class BaseParser(ABC):
    @abstractmethod
    def parse(self, path: Path, document_id: str) -> ParsedDocument:
        pass