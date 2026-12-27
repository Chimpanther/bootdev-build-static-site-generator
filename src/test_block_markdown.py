import unittest

from block_markdown import (
    BlockType,
    block_to_block_type,
    markdown_to_blocks,
    markdown_to_html_node,
)


class TestMarkdownToBlocks(unittest.TestCase):
    def test_splits_document_into_blocks_and_trims_edges(self):
        markdown = """# This is a heading

This is a paragraph of text. It has some **bold** and _italic_ words inside of it.

- This is the first list item in a list block
- This is a list item
- This is another list item"""
        self.assertEqual(
            markdown_to_blocks(markdown),
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                "- This is the first list item in a list block\n"
                "- This is a list item\n"
                "- This is another list item",
            ],
        )

    def test_keeps_single_newlines_inside_blocks(self):
        markdown = (
            "This is **bolded** paragraph\n\n"
            "This is another paragraph with _italic_ text and code here\n"
            "This is the same paragraph on a new line\n\n"
            "- This is a list\n"
            "- with items"
        )
        self.assertEqual(
            markdown_to_blocks(markdown),
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and code here\n"
                "This is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_ignores_excess_blank_lines_and_whitespace_only_blocks(self):
        markdown = "\n\n  first block  \n  \n\n\nsecond block\n\n"
        self.assertEqual(markdown_to_blocks(markdown), ["first block", "second block"])

    def test_supports_windows_newlines(self):
        self.assertEqual(
            markdown_to_blocks("first\r\n\r\nsecond"),
            ["first", "second"],
        )

    def test_empty_document_returns_no_blocks(self):
        self.assertEqual(markdown_to_blocks(" \n\n  "), [])


class TestBlockToBlockType(unittest.TestCase):
    def test_classifies_headings_from_one_to_six_hashes(self):
        for count in range(1, 7):
            with self.subTest(count=count):
                self.assertEqual(
                    block_to_block_type("#" * count + " title"),
                    BlockType.HEADING,
                )

    def test_requires_heading_space_and_rejects_seven_hashes(self):
        self.assertEqual(block_to_block_type("#title"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("####### title"), BlockType.PARAGRAPH)

    def test_classifies_multiline_code_fences(self):
        fence = chr(96) * 3
        self.assertEqual(
            block_to_block_type(fence + "python\nprint('hello')\n" + fence),
            BlockType.CODE,
        )
        self.assertEqual(
            block_to_block_type(fence + "\nprint('hello')\n" + fence),
            BlockType.CODE,
        )

    def test_classifies_quotes_with_or_without_space(self):
        self.assertEqual(block_to_block_type("> quote\n> second line"), BlockType.QUOTE)
        self.assertEqual(block_to_block_type(">quote"), BlockType.QUOTE)
        self.assertEqual(block_to_block_type("> quote\nnot a quote"), BlockType.PARAGRAPH)

    def test_classifies_unordered_lists(self):
        self.assertEqual(
            block_to_block_type("- first\n- second"),
            BlockType.UNORDERED_LIST,
        )
        self.assertEqual(block_to_block_type("-first"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("- first\nsecond"), BlockType.PARAGRAPH)

    def test_classifies_ordered_lists_that_start_at_one_and_increment(self):
        self.assertEqual(
            block_to_block_type("1. first\n2. second\n3. third"),
            BlockType.ORDERED_LIST,
        )
        self.assertEqual(block_to_block_type("2. starts too late"), BlockType.PARAGRAPH)
        self.assertEqual(
            block_to_block_type("1. first\n3. skips a number"),
            BlockType.PARAGRAPH,
        )
        self.assertEqual(
            block_to_block_type("1. first\n2. second\nnot a list"),
            BlockType.PARAGRAPH,
        )

    def test_defaults_to_paragraph(self):
        self.assertEqual(block_to_block_type("ordinary text"), BlockType.PARAGRAPH)


class TestMarkdownToHtmlNode(unittest.TestCase):
    def test_paragraphs_with_inline_markdown(self):
        markdown = (
            "This is **bolded** paragraph text in a p tag here\n\n"
            "This is another paragraph with _italic_ text and "
            + chr(96)
            + "code"
            + chr(96)
            + " here"
        )
        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p>"
            "<p>This is another paragraph with <i>italic</i> text and "
            "<code>code</code> here</p></div>",
        )

    def test_heading_levels(self):
        markdown = "# one\n\n### three\n\n###### six"
        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><h1>one</h1><h3>three</h3><h6>six</h6></div>",
        )

    def test_unordered_and_ordered_lists(self):
        markdown = "- first\n- **second**\n\n1. alpha\n2. beta"
        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><ul><li>first</li><li><b>second</b></li></ul>"
            "<ol><li>alpha</li><li>beta</li></ol></div>",
        )

    def test_quote_block(self):
        markdown = "> first line\n> **second**"
        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><blockquote>first line <b>second</b></blockquote></div>",
        )

    def test_code_block_keeps_inline_markdown_literal(self):
        fence = chr(96) * 3
        markdown = fence + "\nThis is _literal_ and **literal**\n" + fence
        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            "<div><pre><code>This is _literal_ and **literal**</code></pre></div>",
        )

    def test_full_document_contains_expected_nested_nodes(self):
        markdown = (
            "# Title\n\n"
            "See [Boot.dev](https://boot.dev) and "
            "![cat](https://img.example/cat.png).\n\n"
            "> a quote"
        )
        self.assertEqual(
            markdown_to_html_node(markdown).to_html(),
            '<div><h1>Title</h1><p>See <a href="https://boot.dev">Boot.dev</a> and '
            '<img src="https://img.example/cat.png" alt="cat"></img>.</p>'
            "<blockquote>a quote</blockquote></div>",
        )

    def test_empty_document_returns_empty_div(self):
        self.assertEqual(markdown_to_html_node("").to_html(), "<div></div>")


if __name__ == "__main__":
    unittest.main()
