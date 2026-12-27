import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html_without_props(self):
        self.assertEqual(HTMLNode().props_to_html(), "")
        self.assertEqual(HTMLNode(props={}).props_to_html(), "")

    def test_props_to_html_with_one_attribute(self):
        node = HTMLNode(props={"href": "https://www.google.com"})
        self.assertEqual(node.props_to_html(), ' href="https://www.google.com"')

    def test_props_to_html_with_multiple_attributes(self):
        node = HTMLNode(props={"href": "https://www.google.com", "target": "_blank"})
        self.assertEqual(
            node.props_to_html(),
            ' href="https://www.google.com" target="_blank"',
        )

    def test_props_to_html_escapes_attribute_values(self):
        node = HTMLNode(props={"title": 'say "hello" & goodbye'})
        self.assertEqual(node.props_to_html(), ' title="say &quot;hello&quot; &amp; goodbye"')

    def test_to_html_is_abstract_for_now(self):
        with self.assertRaises(NotImplementedError):
            HTMLNode().to_html()

    def test_repr_includes_node_fields(self):
        child = HTMLNode(tag="span", value="child")
        rendered = repr(HTMLNode("div", "parent", [child], {"id": "root"}))
        self.assertIn("div", rendered)
        self.assertIn("parent", rendered)
        self.assertIn("HTMLNode(span, child", rendered)
        self.assertIn("'id': 'root'", rendered)

    def test_leaf_to_html_paragraph(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_with_attributes(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_without_tag_returns_raw_text(self):
        node = LeafNode(None, "raw text")
        self.assertEqual(node.to_html(), "raw text")

    def test_leaf_without_value_raises(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_repr_does_not_include_children(self):
        rendered = repr(LeafNode("p", "value"))
        self.assertEqual(rendered, "LeafNode(p, value, None)")
    def test_parent_to_html_with_children(self):
        parent = ParentNode("div", [LeafNode("span", "child")])
        self.assertEqual(parent.to_html(), "<div><span>child</span></div>")

    def test_parent_to_html_with_grandchildren(self):
        grandchild = LeafNode("b", "grandchild")
        child = ParentNode("span", [grandchild])
        parent = ParentNode("div", [child])
        self.assertEqual(
            parent.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_parent_to_html_with_multiple_children_and_props(self):
        parent = ParentNode(
            "p",
            [LeafNode(None, "plain "), LeafNode("i", "italic")],
            {"class": "copy"},
        )
        self.assertEqual(
            parent.to_html(),
            '<p class="copy">plain <i>italic</i></p>',
        )

    def test_parent_to_html_with_no_children(self):
        self.assertEqual(ParentNode("div", []).to_html(), "<div></div>")

    def test_parent_without_tag_raises(self):
        with self.assertRaisesRegex(ValueError, "must have a tag"):
            ParentNode(None, []).to_html()

    def test_parent_without_children_raises(self):
        with self.assertRaisesRegex(ValueError, "must have children"):
            ParentNode("div", None).to_html()




if __name__ == "__main__":
    unittest.main()
