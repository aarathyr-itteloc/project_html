import unittest

from block_markdown import (
    BlockType,
    block_to_block_type,
    block_to_html_node,
    code_to_html_node,
    heading_to_html_node,
    markdown_to_blocks,
    markdown_to_html_node,
    ordered_list_to_html_node,
    paragraph_to_html_node,
    quote_to_html_node,
    text_to_children,
    unordered_list_to_html_node,
)


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        self.assertEqual(
            markdown_to_blocks(md),
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\n"  # noqa: ISC004
                "This is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_extra_blank_lines(self):
        self.assertEqual(markdown_to_blocks("a\n\n\n\nb\n\n"), ["a", "b"])

    def test_markdown_to_blocks_empty(self):
        self.assertEqual(markdown_to_blocks(""), [])


class TestBlockToBlockType(unittest.TestCase):
    def test_paragraph(self):
        self.assertEqual(block_to_block_type("Solo un paragrafo"), BlockType.PARAGRAPH)

    def test_multiline_paragraph(self):
        block = "prima riga\nseconda riga"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_headings_all_levels(self):
        for n in range(1, 7):
            block = "#" * n + " Titolo"
            self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_heading_seven_hashes_is_paragraph(self):
        self.assertEqual(block_to_block_type("####### Titolo"), BlockType.PARAGRAPH)

    def test_heading_without_space_is_paragraph(self):
        self.assertEqual(block_to_block_type("#Titolo"), BlockType.PARAGRAPH)

    def test_code(self):
        block = "```\nprint('ciao')\nx = 1\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_code_empty(self):
        self.assertEqual(block_to_block_type("```\n```"), BlockType.CODE)

    def test_code_not_closed_is_paragraph(self):
        self.assertEqual(block_to_block_type("```\ncodice"), BlockType.PARAGRAPH)

    def test_code_single_line_is_paragraph(self):
        self.assertEqual(block_to_block_type("```codice```"), BlockType.PARAGRAPH)

    def test_quote(self):
        block = "> prima riga\n> seconda riga"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_quote_without_space(self):
        block = ">prima\n>seconda"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_quote_missing_marker_is_paragraph(self):
        block = "> prima riga\nseconda riga"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_unordered_list(self):
        block = "- uno\n- due\n- tre"
        self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)

    def test_unordered_list_single_item(self):
        self.assertEqual(block_to_block_type("- uno"), BlockType.UNORDERED_LIST)

    def test_unordered_list_without_space_is_paragraph(self):
        self.assertEqual(block_to_block_type("-uno\n-due"), BlockType.PARAGRAPH)

    def test_unordered_list_mixed_is_paragraph(self):
        block = "- uno\ndue\n- tre"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_ordered_list(self):
        block = "1. uno\n2. due\n3. tre"
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_single_item(self):
        self.assertEqual(block_to_block_type("1. uno"), BlockType.ORDERED_LIST)

    def test_ordered_list_not_starting_at_one_is_paragraph(self):
        block = "2. due\n3. tre"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_ordered_list_skipped_number_is_paragraph(self):
        block = "1. uno\n3. tre"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_ordered_list_ten_items(self):
        block = "\n".join(f"{i}. voce" for i in range(1, 11))
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_without_space_is_paragraph(self):
        self.assertEqual(block_to_block_type("1.uno"), BlockType.PARAGRAPH)


class TestTextToChildren(unittest.TestCase):
    def test_plain_text(self):
        children = text_to_children("solo testo")
        html = "".join(child.to_html() for child in children)
        self.assertEqual(html, "solo testo")

    def test_bold_and_italic(self):
        children = text_to_children("Un **grassetto** e _corsivo_")
        html = "".join(child.to_html() for child in children)
        self.assertEqual(html, "Un <b>grassetto</b> e <i>corsivo</i>")

    def test_code(self):
        children = text_to_children("usa `print` qui")
        html = "".join(child.to_html() for child in children)
        self.assertEqual(html, "usa <code>print</code> qui")

    def test_link(self):
        children = text_to_children("Un [link](https://boot.dev) qui")
        html = "".join(child.to_html() for child in children)
        self.assertEqual(html, 'Un <a href="https://boot.dev">link</a> qui')

    def test_image(self):
        children = text_to_children("![alt](https://x.com/a.png)")
        html = "".join(child.to_html() for child in children)
        self.assertEqual(html, '<img src="https://x.com/a.png" alt="alt"></img>')

    def test_returns_one_node_per_piece(self):
        children = text_to_children("a **b** c")
        self.assertEqual(len(children), 3)


class TestParagraphToHTMLNode(unittest.TestCase):
    def test_paragraph(self):
        node = paragraph_to_html_node("riga uno\nriga due")
        self.assertEqual(node.to_html(), "<p>riga uno riga due</p>")

    def test_paragraph_single_line(self):
        node = paragraph_to_html_node("una riga")
        self.assertEqual(node.to_html(), "<p>una riga</p>")

    def test_paragraph_inline(self):
        node = paragraph_to_html_node("un **grassetto** qui")
        self.assertEqual(node.to_html(), "<p>un <b>grassetto</b> qui</p>")


class TestHeadingToHTMLNode(unittest.TestCase):
    def test_heading_levels(self):
        for n in range(1, 7):
            node = heading_to_html_node("#" * n + " Titolo")
            self.assertEqual(node.to_html(), f"<h{n}>Titolo</h{n}>")

    def test_heading_inline(self):
        node = heading_to_html_node("## Un **grassetto**")
        self.assertEqual(node.to_html(), "<h2>Un <b>grassetto</b></h2>")

    def test_heading_invalid_raises(self):
        with self.assertRaises(ValueError):
            heading_to_html_node("####### troppo")

    def test_heading_without_space_raises(self):
        with self.assertRaises(ValueError):
            heading_to_html_node("#Titolo")


class TestQuoteToHTMLNode(unittest.TestCase):
    def test_quote(self):
        node = quote_to_html_node("> prima riga\n> seconda riga")
        self.assertEqual(
            node.to_html(),
            "<blockquote>prima riga seconda riga</blockquote>",
        )

    def test_quote_without_space(self):
        node = quote_to_html_node(">prima\n>seconda")
        self.assertEqual(node.to_html(), "<blockquote>prima seconda</blockquote>")

    def test_quote_single_line(self):
        node = quote_to_html_node("> una riga")
        self.assertEqual(node.to_html(), "<blockquote>una riga</blockquote>")

    def test_quote_inline(self):
        node = quote_to_html_node("> un **grassetto**")
        self.assertEqual(
            node.to_html(),
            "<blockquote>un <b>grassetto</b></blockquote>",
        )

    def test_quote_invalid_raises(self):
        with self.assertRaises(ValueError):
            quote_to_html_node("> ok\nnon ok")


class TestUnorderedListToHTMLNode(unittest.TestCase):
    def test_unordered_list(self):
        node = unordered_list_to_html_node("- uno\n- due\n- tre")
        self.assertEqual(
            node.to_html(),
            "<ul><li>uno</li><li>due</li><li>tre</li></ul>",
        )

    def test_unordered_list_single_item(self):
        node = unordered_list_to_html_node("- uno")
        self.assertEqual(node.to_html(), "<ul><li>uno</li></ul>")

    def test_unordered_list_inline(self):
        node = unordered_list_to_html_node("- un **grassetto**\n- un _corsivo_")
        self.assertEqual(
            node.to_html(),
            "<ul><li>un <b>grassetto</b></li><li>un <i>corsivo</i></li></ul>",
        )

    def test_unordered_list_invalid_raises(self):
        with self.assertRaises(ValueError):
            unordered_list_to_html_node("- ok\nnon ok")


class TestOrderedListToHTMLNode(unittest.TestCase):
    def test_ordered_list(self):
        node = ordered_list_to_html_node("1. uno\n2. due\n3. tre")
        self.assertEqual(
            node.to_html(),
            "<ol><li>uno</li><li>due</li><li>tre</li></ol>",
        )

    def test_ordered_list_single_item(self):
        node = ordered_list_to_html_node("1. uno")
        self.assertEqual(node.to_html(), "<ol><li>uno</li></ol>")

    def test_ordered_list_inline(self):
        node = ordered_list_to_html_node("1. un **grassetto**\n2. un _corsivo_")
        self.assertEqual(
            node.to_html(),
            "<ol><li>un <b>grassetto</b></li><li>un <i>corsivo</i></li></ol>",
        )

    def test_ordered_list_ten_items(self):
        block = "\n".join(f"{i}. voce" for i in range(1, 11))
        node = ordered_list_to_html_node(block)
        self.assertEqual(node.to_html().count("<li>"), 10)

    def test_ordered_list_wrong_numbering_raises(self):
        with self.assertRaises(ValueError):
            ordered_list_to_html_node("1. uno\n3. tre")


class TestCodeToHTMLNode(unittest.TestCase):
    def test_codeblock(self):
        block = (
            "```\nThis is text that _should_ remain\n"
            "the **same** even with inline stuff\n```"
        )
        node = code_to_html_node(block)
        self.assertEqual(
            node.to_html(),
            "<pre><code>This is text that _should_ remain\n"
            "the **same** even with inline stuff\n</code></pre>",
        )

    def test_codeblock_empty(self):
        node = code_to_html_node("```\n```")
        self.assertEqual(node.to_html(), "<pre><code></code></pre>")

    def test_codeblock_invalid_raises(self):
        with self.assertRaises(ValueError):
            code_to_html_node("```codice```")


class TestBlockToHTMLNode(unittest.TestCase):
    def test_dispatch_paragraph(self):
        node = block_to_html_node("testo")
        self.assertEqual(node.to_html(), "<p>testo</p>")

    def test_dispatch_heading(self):
        node = block_to_html_node("### Titolo")
        self.assertEqual(node.to_html(), "<h3>Titolo</h3>")

    def test_dispatch_quote(self):
        node = block_to_html_node("> citazione")
        self.assertEqual(node.to_html(), "<blockquote>citazione</blockquote>")

    def test_dispatch_unordered_list(self):
        node = block_to_html_node("- uno\n- due")
        self.assertEqual(node.to_html(), "<ul><li>uno</li><li>due</li></ul>")

    def test_dispatch_ordered_list(self):
        node = block_to_html_node("1. uno\n2. due")
        self.assertEqual(node.to_html(), "<ol><li>uno</li><li>due</li></ol>")

    def test_dispatch_code(self):
        node = block_to_html_node("```\nx\n```")
        self.assertEqual(node.to_html(), "<pre><code>x\n</code></pre>")


class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p>"
            "<p>This is another paragraph with <i>italic</i> text and "
            "<code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\n"
            "the **same** even with inline stuff\n</code></pre></div>",
        )

    def test_heading_and_paragraph(self):
        md = "# Titolo\n\nUn **grassetto** qui"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><h1>Titolo</h1><p>Un <b>grassetto</b> qui</p></div>",
        )

    def test_lists(self):
        md = "- uno\n- due _corsivo_\n\n1. primo\n2. secondo"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><ul><li>uno</li><li>due <i>corsivo</i></li></ul>"
            "<ol><li>primo</li><li>secondo</li></ol></div>",
        )

    def test_quote(self):
        md = "> prima\n> seconda"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(html, "<div><blockquote>prima seconda</blockquote></div>")

    def test_mixed_document(self):
        md = "## Titolo\n\nTesto\n\n```\ncodice _x_\n```\n\n- voce"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><h2>Titolo</h2><p>Testo</p>"
            "<pre><code>codice _x_\n</code></pre><ul><li>voce</li></ul></div>",
        )

    def test_root_is_div(self):
        node = markdown_to_html_node("testo")
        self.assertEqual(node.tag, "div")

    def test_empty_document(self):
        self.assertEqual(markdown_to_html_node("").to_html(), "<div></div>")


if __name__ == "__main__":
    unittest.main()
