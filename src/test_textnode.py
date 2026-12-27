import unittest

from textnode import TextNode, TextType, text_node_to_html_node


class TestTextNode(unittest.TestCase):
    def test_equal_nodes_with_default_url(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)
        self.assertIsNone(node.url)

    def test_equal_nodes_with_url(self):
        node = TextNode("anchor text", TextType.LINK, "https://www.boot.dev")
        node2 = TextNode("anchor text", TextType.LINK, "https://www.boot.dev")
        self.assertEqual(node, node2)

    def test_different_text_is_not_equal(self):
        node = TextNode("first", TextType.TEXT)
        node2 = TextNode("second", TextType.TEXT)
        self.assertNotEqual(node, node2)

    def test_different_type_is_not_equal(self):
        node = TextNode("same", TextType.TEXT)
        node2 = TextNode("same", TextType.BOLD)
        self.assertNotEqual(node, node2)

    def test_different_url_is_not_equal(self):
        node = TextNode("same", TextType.LINK, "https://one.example")
        node2 = TextNode("same", TextType.LINK, "https://two.example")
        self.assertNotEqual(node, node2)

    def test_repr_uses_enum_value(self):
        node = TextNode("anchor text", TextType.LINK, "https://www.boot.dev")
        self.assertEqual(
            repr(node),
            "TextNode(anchor text, link, https://www.boot.dev)",
        )

    def test_text_node_to_html_node_text(self):
        node = text_node_to_html_node(TextNode("plain text", TextType.TEXT))
        self.assertIsNone(node.tag)
        self.assertEqual(node.value, "plain text")

    def test_text_node_to_html_node_bold(self):
        node = text_node_to_html_node(TextNode("bold text", TextType.BOLD))
        self.assertEqual(node.to_html(), "<b>bold text</b>")

    def test_text_node_to_html_node_italic(self):
        node = text_node_to_html_node(TextNode("italic text", TextType.ITALIC))
        self.assertEqual(node.to_html(), "<i>italic text</i>")

    def test_text_node_to_html_node_code(self):
        node = text_node_to_html_node(TextNode("print(1)", TextType.CODE))
        self.assertEqual(node.to_html(), "<code>print(1)</code>")

    def test_text_node_to_html_node_link(self):
        node = text_node_to_html_node(
            TextNode("Boot.dev", TextType.LINK, "https://www.boot.dev")
        )
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.boot.dev">Boot.dev</a>',
        )

    def test_text_node_to_html_node_image(self):
        node = text_node_to_html_node(
            TextNode("A cat", TextType.IMAGE, "https://example.com/cat.png")
        )
        self.assertEqual(node.tag, "img")
        self.assertEqual(node.value, "")
        self.assertEqual(
            node.props,
            {"src": "https://example.com/cat.png", "alt": "A cat"},
        )

    def test_link_without_url_raises(self):
        with self.assertRaisesRegex(ValueError, "requires a URL"):
            text_node_to_html_node(TextNode("link", TextType.LINK))

    def test_unknown_text_type_raises(self):
        with self.assertRaisesRegex(ValueError, "Unknown TextType"):
            text_node_to_html_node(TextNode("unknown", "other"))



if __name__ == "__main__":
    unittest.main()
