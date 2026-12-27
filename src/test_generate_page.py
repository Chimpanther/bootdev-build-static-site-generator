import tempfile
import unittest
from pathlib import Path

from main import extract_title, generate_page


class TestExtractTitle(unittest.TestCase):
    def test_returns_trimmed_h1_title(self):
        self.assertEqual(extract_title("## Subtitle\n\n#  Tolkien Fan Club  "), "Tolkien Fan Club")

    def test_raises_when_there_is_no_h1(self):
        with self.assertRaisesRegex(ValueError, "missing an h1"):
            extract_title("## only a lower-level heading")


class TestGeneratePage(unittest.TestCase):
    def test_generates_page_and_creates_parent_directories(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "content.md"
            template = root / "template.html"
            destination = root / "nested" / "public" / "index.html"

            source.write_text("# Example\n\nHello **world**.", encoding="utf-8")
            template.write_text(
                "<title>{{ Title }}</title><article>{{ Content }}</article>",
                encoding="utf-8",
            )
            generate_page(str(source), str(template), str(destination))

            self.assertEqual(
                destination.read_text(encoding="utf-8"),
                "<title>Example</title><article><div><h1>Example</h1>"
                "<p>Hello <b>world</b>.</p></div></article>",
            )


if __name__ == "__main__":
    unittest.main()
