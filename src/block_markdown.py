from enum import Enum

from inline_markdown import text_to_textnodes
from src.htmlnode import HTMLNode, ParentNode
from textnode import TextNode, TextType, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def markdown_to_blocks(markdown: str) -> list[str]:
    blocks = markdown.split("\n\n")
    result: list[str] = []
    for block in blocks:
        block = block.strip()
        if block == "":
            continue
        result.append(block)
    return result

def block_to_block_type(block: str) -> BlockType:
    lines = block.split("\n")

    # Heading: 1-6 '#' followed by a space
    if block.startswith(
        ("# ", "## ", "### ", "#### ", "##### ", "###### ")
    ):
        return BlockType.HEADING

    # Code: starts with ``` + newline, ends with ```
    if len(lines) > 1 and lines[0].startswith("```") and lines[-1] == "```":
        return BlockType.CODE

    # Quote: every line starts with '>'
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    # Unordered list: every line starts with '- '
    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    # Ordered list: lines start with '1. ', '2. ', '3. ', ...
    if all(line.startswith(f"{i}. ") for i, line in enumerate(lines, start=1)):
        return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH


def markdown_to_html_node(markdown) -> HTMLNode:
    blocks = markdown_to_blocks(markdown)
    children: list[HTMLNode] = []
    for block in blocks:
        children.append(block_to_html_node(block))
    return ParentNode("div", children)

def block_to_html_node(block: str) -> HTMLNode:
    block_type = block_to_block_type(block)
    match block_type:
        case BlockType.PARAGRAPH:
            return paragraph_to_html_node(block)
        case BlockType.HEADING:
            return heading_to_html_node(block)
        case BlockType.QUOTE:
            return quote_to_html_node(block)
        case BlockType.UNORDERED_LIST:
            return unordered_list_to_html_node(block)
        case BlockType.ORDERED_LIST:
            return ordered_list_to_html_node(block)
        case BlockType.CODE:
            return code_to_html_node(block)
        case _:
            raise ValueError(f"unknown block type: {block_type!r}")

def paragraph_to_html_node(block: str) -> HTMLNode:
    text=block.replace("\n", " ")
    children=text_to_children(text)
    return ParentNode("p", children)

def heading_to_html_node(block: str) -> HTMLNode:
    level = 0
    for char in block:
        if char == "#":
            level += 1
        else:
            break
    if level < 1 or level > 6 or block[level : level + 1] != " ":
        raise ValueError(f"invalid heading level: {block!r}")
    text = block[level + 1 :]
    children = text_to_children(text)
    return ParentNode(f"h{level}", children)

def quote_to_html_node(block: str) -> HTMLNode:
    new_lines: list[str] = []
    for line in block.split("\n"):
        if not line.startswith(">"):
            raise ValueError(f"invalid quote block: {block!r}")
        new_lines.append(line.lstrip(">").strip())
    text = " ".join(new_lines)
    children = text_to_children(text)
    return ParentNode("blockquote", children)

def unordered_list_to_html_node(block: str) -> HTMLNode:
    items: list[HTMLNode] = []
    for line in block.split("\n"):
        if not line.startswith("- "):
            raise ValueError(f"invalid unordered list: {block!r}")
        text = line[2:]
        children = text_to_children(text)
        items.append(ParentNode("li", children))
    return ParentNode("ul", items)

def ordered_list_to_html_node(block: str) -> HTMLNode:
    items: list[HTMLNode] = []
    for i, line in enumerate(block.split("\n"), start=1):
        prefix = f"{i}. "
        if not line.startswith(prefix):
            raise ValueError(f"invalid ordered list: {block!r}")
        text = line[len(prefix) :]
        children = text_to_children(text)
        items.append(ParentNode("li", children))
    return ParentNode("ol", items)

def code_to_html_node(block: str) -> HTMLNode:
    if not block.startswith("```\n") or not block.endswith("```"):
        raise ValueError(f"invalid code block: {block!r}")
    text = block[4:-3]
    raw_node = TextNode(text, TextType.TEXT)
    child = text_node_to_html_node(raw_node)
    code = ParentNode("code", [child])
    return ParentNode("pre", [code])

def text_to_children(text: str) -> list[HTMLNode]:
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html_node(node) for node in text_nodes]
