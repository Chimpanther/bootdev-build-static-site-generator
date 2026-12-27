from __future__ import annotations

import re
from collections.abc import Callable

from textnode import TextNode, TextType


def split_nodes_delimiter(
    old_nodes: list[TextNode],
    delimiter: str,
    text_type: TextType,
) -> list[TextNode]:
    if not delimiter:
        raise ValueError("delimiter cannot be empty")

    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type is not TextType.TEXT:
            new_nodes.append(node)
            continue

        sections = node.text.split(delimiter)
        if len(sections) == 1:
            new_nodes.append(node)
            continue
        if len(sections) % 2 == 0:
            raise ValueError(f"Unmatched delimiter: {delimiter!r}")

        for index, section in enumerate(sections):
            if not section:
                continue
            section_type = TextType.TEXT if index % 2 == 0 else text_type
            new_nodes.append(TextNode(section, section_type))

    return new_nodes


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    """Return each Markdown image's alt text and destination URL."""
    return re.findall(r"!\[(.*?)\]\((.*?)\)", text)


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    """Return Markdown link text and destination URLs, excluding images."""
    return re.findall(r"(?<!!)\[(.*?)\]\((.*?)\)", text)


def _split_nodes_by_markdown(
    old_nodes: list[TextNode],
    extractor: Callable[[str], list[tuple[str, str]]],
    text_type: TextType,
    prefix: str,
) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type is not TextType.TEXT:
            new_nodes.append(node)
            continue

        matches = extractor(node.text)
        if not matches:
            new_nodes.append(node)
            continue

        remaining = node.text
        for label, url in matches:
            markdown = f"{prefix}[{label}]({url})"
            before, separator, after = remaining.partition(markdown)
            if not separator:
                raise ValueError(f"Could not locate extracted Markdown: {markdown!r}")
            if before:
                new_nodes.append(TextNode(before, TextType.TEXT))
            new_nodes.append(TextNode(label, text_type, url))
            remaining = after

        if remaining:
            new_nodes.append(TextNode(remaining, TextType.TEXT))

    return new_nodes


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_nodes_by_markdown(
        old_nodes,
        extract_markdown_images,
        TextType.IMAGE,
        "!",
    )


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_nodes_by_markdown(
        old_nodes,
        extract_markdown_links,
        TextType.LINK,
        "",
    )


def text_to_textnodes(text: str) -> list[TextNode]:
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, chr(96), TextType.CODE)
    return nodes
