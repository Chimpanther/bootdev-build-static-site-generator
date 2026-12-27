import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)
from textnode import TextNode, TextType


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_splits_bold_text(self):
        old = [TextNode("before **bold** after", TextType.TEXT)]
        result = split_nodes_delimiter(old, "**", TextType.BOLD)
        self.assertEqual(
            result,
            [
                TextNode("before ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" after", TextType.TEXT),
            ],
        )

    def test_splits_multiple_delimited_sections(self):
        old = [TextNode("**one** and **two**", TextType.TEXT)]
        result = split_nodes_delimiter(old, "**", TextType.BOLD)
        self.assertEqual(
            result,
            [
                TextNode("one", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("two", TextType.BOLD),
            ],
        )

    def test_supports_italic_and_code_delimiters(self):
        italic = split_nodes_delimiter(
            [TextNode("_soft_", TextType.TEXT)], "_", TextType.ITALIC
        )
        code_delimiter = chr(96)
        code_text = "run " + code_delimiter + "print(1)" + code_delimiter
        code = split_nodes_delimiter(
            [TextNode(code_text, TextType.TEXT)],
            code_delimiter,
            TextType.CODE,
        )
        self.assertEqual(italic, [TextNode("soft", TextType.ITALIC)])
        self.assertEqual(
            code,
            [
                TextNode("run ", TextType.TEXT),
                TextNode("print(1)", TextType.CODE),
            ],
        )

    def test_preserves_non_text_nodes(self):
        bold = TextNode("already bold", TextType.BOLD)
        result = split_nodes_delimiter(
            [bold, TextNode("**new**", TextType.TEXT)],
            "**",
            TextType.BOLD,
        )
        self.assertIs(result[0], bold)
        self.assertEqual(result[1:], [TextNode("new", TextType.BOLD)])

    def test_leaves_text_unchanged_without_delimiter(self):
        node = TextNode("plain text", TextType.TEXT)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertIs(result[0], node)

    def test_unmatched_delimiter_raises(self):
        with self.assertRaisesRegex(ValueError, "Unmatched delimiter"):
            split_nodes_delimiter(
                [TextNode("unclosed **bold", TextType.TEXT)],
                "**",
                TextType.BOLD,
            )

    def test_empty_delimiter_raises(self):
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            split_nodes_delimiter(
                [TextNode("plain", TextType.TEXT)],
                "",
                TextType.BOLD,
            )


class TestExtractMarkdownImages(unittest.TestCase):
    def test_extracts_image_alt_text_and_urls(self):
        text = (
            "This is text with a ![rick roll](https://img.example/a.gif) "
            "and ![obi wan](https://img.example/b.jpeg)"
        )
        self.assertEqual(
            extract_markdown_images(text),
            [
                ("rick roll", "https://img.example/a.gif"),
                ("obi wan", "https://img.example/b.jpeg"),
            ],
        )

    def test_returns_empty_list_when_there_are_no_images(self):
        self.assertEqual(extract_markdown_images("plain [link](https://x.test)"), [])


class TestExtractMarkdownLinks(unittest.TestCase):
    def test_extracts_links_and_excludes_images(self):
        text = (
            "[to boot dev](https://www.boot.dev) "
            "![image](https://img.example/a.png) "
            "[to youtube](https://youtube.com/@bootdotdev)"
        )
        self.assertEqual(
            extract_markdown_links(text),
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://youtube.com/@bootdotdev"),
            ],
        )

    def test_returns_empty_list_when_there_are_no_links(self):
        self.assertEqual(extract_markdown_links("plain ![image](https://x.test)"), [])


class TestSplitNodesImage(unittest.TestCase):
    def test_splits_multiple_images_and_preserves_surrounding_text(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/a.png) "
            "and another ![second image](https://i.imgur.com/b.png)",
            TextType.TEXT,
        )
        self.assertEqual(
            split_nodes_image([node]),
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/a.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/b.png"),
            ],
        )

    def test_preserves_existing_nodes_and_plain_text(self):
        existing = TextNode("already bold", TextType.BOLD)
        plain = TextNode("plain text", TextType.TEXT)
        result = split_nodes_image([existing, plain])
        self.assertIs(result[0], existing)
        self.assertIs(result[1], plain)

    def test_handles_adjacent_images(self):
        node = TextNode("![a](a.png)![b](b.png)", TextType.TEXT)
        self.assertEqual(
            split_nodes_image([node]),
            [
                TextNode("a", TextType.IMAGE, "a.png"),
                TextNode("b", TextType.IMAGE, "b.png"),
            ],
        )


class TestSplitNodesLink(unittest.TestCase):
    def test_splits_multiple_links_and_preserves_surrounding_text(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) "
            "and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertEqual(
            split_nodes_link([node]),
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube",
                    TextType.LINK,
                    "https://www.youtube.com/@bootdotdev",
                ),
            ],
        )

    def test_does_not_split_images_as_links(self):
        node = TextNode("![image](https://img.example/a.png)", TextType.TEXT)
        self.assertIs(split_nodes_link([node])[0], node)

    def test_preserves_existing_nodes_and_plain_text(self):
        image = TextNode("already image", TextType.IMAGE, "a.png")
        plain = TextNode("plain text", TextType.TEXT)
        result = split_nodes_link([image, plain])
        self.assertIs(result[0], image)
        self.assertIs(result[1], plain)


class TestTextToTextnodes(unittest.TestCase):
    def test_converts_all_inline_markdown_types(self):
        text = (
            "This is **text** with an _italic_ word and a "
            + chr(96)
            + "code block"
            + chr(96)
            + " and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg)"
            + " and a [link](https://boot.dev)"
        )
        self.assertEqual(
            text_to_textnodes(text),
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image",
                    TextType.IMAGE,
                    "https://i.imgur.com/fJRm4Vk.jpeg",
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
        )

    def test_plain_text_is_preserved(self):
        node = TextNode("plain text", TextType.TEXT)
        self.assertEqual(text_to_textnodes("plain text"), [node])


if __name__ == "__main__":
    unittest.main()
