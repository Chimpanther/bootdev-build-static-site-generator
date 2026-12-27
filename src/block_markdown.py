from __future__ import annotations

import re
from enum import Enum

from htmlnode import LeafNode, ParentNode
from inline_markdown import text_to_textnodes
from textnode import TextNode, TextType, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def markdown_to_blocks(markdown: str) -> list[str]:
    """Split a Markdown document into non-empty, trimmed blocks."""
    normalized = markdown.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.strip():
        return []

    blocks = re.split(r"\n[ \t]*\n+", normalized.strip())
    return [block.strip() for block in blocks if block.strip()]


def block_to_block_type(block: str) -> BlockType:
    """Classify one trimmed Markdown block."""
    if re.match(r"^#{1,6} ", block):
        return BlockType.HEADING

    lines = block.splitlines()
    fence = chr(96) * 3
    if len(lines) >= 2 and lines[0].startswith(fence) and lines[-1] == fence:
        return BlockType.CODE

    if lines and all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    if lines and all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    if lines:
        expected_number = 1
        for line in lines:
            match = re.match(r"^(\d+)\. ", line)
            if match is None or int(match.group(1)) != expected_number:
                break
            expected_number += 1
        else:
            return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH


def _text_to_children(text: str):
    return [
        text_node_to_html_node(text_node)
        for text_node in text_to_textnodes(text)
    ]


def _list_item_text(line: str, block_type: BlockType) -> str:
    if block_type is BlockType.UNORDERED_LIST:
        return line[2:]
    match = re.match(r"^\d+\. (.*)$", line)
    if match is None:
        raise ValueError(f"Invalid ordered list item: {line!r}")
    return match.group(1)


def _block_to_html_node(block: str) -> ParentNode:
    block_type = block_to_block_type(block)
    lines = block.splitlines()

    if block_type is BlockType.HEADING:
        level = len(block) - len(block.lstrip("#"))
        text = block[level + 1 :]
        return ParentNode(f"h{level}", _text_to_children(text))

    if block_type is BlockType.CODE:
        code = "\n".join(lines[1:-1])
        code_text = text_node_to_html_node(TextNode(code, TextType.TEXT))
        return ParentNode("pre", [ParentNode("code", [code_text])])

    if block_type is BlockType.QUOTE:
        quote = " ".join(
            line[2:] if line.startswith("> ") else line[1:]
            for line in lines
        )
        return ParentNode("blockquote", _text_to_children(quote))

    if block_type in (BlockType.UNORDERED_LIST, BlockType.ORDERED_LIST):
        tag = "ul" if block_type is BlockType.UNORDERED_LIST else "ol"
        items = [
            ParentNode("li", _text_to_children(_list_item_text(line, block_type)))
            for line in lines
        ]
        return ParentNode(tag, items)

    paragraph = " ".join(lines)
    return ParentNode("p", _text_to_children(paragraph))


def markdown_to_html_node(markdown: str) -> ParentNode:
    """Convert a full Markdown document into a div containing its HTML blocks."""
    blocks = markdown_to_blocks(markdown)
    children = [_block_to_html_node(block) for block in blocks]
    return ParentNode("div", children)
