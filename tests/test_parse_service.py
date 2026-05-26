from pathlib import Path
import unittest

from app.services.parse_service import ParseService
from scripts.generate_sample_files import ensure_sample_files


class ParseServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        ensure_sample_files()
        cls.service = ParseService()
        cls.samples_dir = Path("data/samples")

    def test_email_parser_extracts_metadata(self) -> None:
        result = self.service.parse_file(self.samples_dir / "request_email.txt")

        self.assertEqual(result.parse_status, "parsed")
        self.assertEqual(result.metadata["from"], "client@example.com")
        self.assertIn("Запрос КП", result.metadata["subject"])
        self.assertGreaterEqual(len(result.text_blocks), 3)

    def test_pdf_parser_reads_text(self) -> None:
        result = self.service.parse_file(self.samples_dir / "request.pdf")

        self.assertEqual(result.source_type, "pdf")
        self.assertIn(result.parse_status, {"parsed", "partial"})
        self.assertIn("Grundfos", result.raw_text)

    def test_xlsx_parser_marks_header_quality_warnings(self) -> None:
        result = self.service.parse_file(self.samples_dir / "request.xlsx")

        self.assertEqual(result.source_type, "xlsx")
        self.assertEqual(result.parse_status, "partial")
        self.assertTrue(any(issue.code == "duplicate_header" for issue in result.warnings))
        self.assertTrue(any(issue.code == "blank_header" for issue in result.warnings))

    def test_missing_file_does_not_fake_source_type(self) -> None:
        result = self.service.parse_file(self.samples_dir / "missing.pdf")

        self.assertEqual(result.source_type, "pdf")
        self.assertEqual(result.parse_status, "failed")
        self.assertEqual(result.errors[0].code, "file_not_found")

    def test_unsupported_extension_returns_unknown_type(self) -> None:
        tmp_path = self.samples_dir / "unsupported.csv"
        tmp_path.write_text("a,b\n1,2\n", encoding="utf-8")
        self.addCleanup(tmp_path.unlink)

        result = self.service.parse_file(tmp_path)

        self.assertEqual(result.source_type, "unknown")
        self.assertEqual(result.parse_status, "failed")
        self.assertEqual(result.errors[0].code, "parser_resolution_failed")


if __name__ == "__main__":
    unittest.main()
