from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

from generator.mdblocks import drop_duplicate_heading, parse_inline, parse_markdown


class WordGenerator:
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.output.directory) / "docx"
        self.book_title = config.book.title
        self.book_author = config.book.author
        self.book_version = config.book.version
        self.document = Document()
        self._setup_styles()
        self._add_cover()

    def _setup_styles(self):
        self._style_font("Heading 1", "微软雅黑", 16, bold=True)
        self._style_font("Heading 2", "微软雅黑", 14, bold=True)
        self._style_font("Heading 3", "微软雅黑", 12, bold=True)
        self._style_font("Normal", "宋体", 11)
        self.document.styles["Normal"].paragraph_format.line_spacing = 1.5

    def _style_font(self, style_name, font_name, size, bold=None):
        style = self.document.styles[style_name]
        style.font.name = font_name
        style.font.size = Pt(size)
        if bold is not None:
            style.font.bold = bold
        rpr = style.element.get_or_add_rPr()
        rfonts = rpr.get_or_add_rFonts()
        rfonts.set(qn("w:ascii"), font_name)
        rfonts.set(qn("w:hAnsi"), font_name)
        rfonts.set(qn("w:eastAsia"), font_name)

    def _add_cover(self):
        title = self.document.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run(self.book_title)
        run.bold = True
        run.font.size = Pt(22)
        self._apply_run_font(run, "微软雅黑")

        meta = self.document.add_paragraph()
        meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        meta_run = meta.add_run(f"作者：{self.book_author}\n版本：{self.book_version}")
        self._apply_run_font(meta_run, "宋体")
        self.document.add_page_break()

    @staticmethod
    def _apply_run_font(run, font_name, size=None):
        run.font.name = font_name
        if size is not None:
            run.font.size = Pt(size)
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.get_or_add_rFonts()
        rfonts.set(qn("w:ascii"), font_name)
        rfonts.set(qn("w:hAnsi"), font_name)
        rfonts.set(qn("w:eastAsia"), font_name)

    def add_heading1(self, text: str):
        self.document.add_heading(text, level=1)
        return self

    def add_heading2(self, text: str):
        self.document.add_heading(text, level=2)
        return self

    def add_paragraph(self, text: str):
        blocks = (text or "").split("\n\n")
        for block in blocks:
            if block.strip():
                self.document.add_paragraph(block.strip())
        return self

    def add_code_block(self, code: str, language: str = ""):
        paragraph = self.document.add_paragraph()
        run = paragraph.add_run(code)
        self._apply_run_font(run, "Consolas", 10)
        paragraph.paragraph_format.left_indent = Cm(0.74)
        paragraph.paragraph_format.line_spacing = 1.0
        return self

    def add_image_placeholder(self, caption: str = "图片占位"):
        paragraph = self.document.add_paragraph()
        run = paragraph.add_run("[图片: {}]".format(caption))
        run.font.italic = True
        run.font.color.rgb = RGBColor(128, 128, 128)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return self

    def add_page_break(self):
        self.document.add_page_break()
        return self

    def add_markdown(self, markdown: str, chapter_title: str = None):
        if chapter_title:
            self.add_heading1(chapter_title)
        blocks = parse_markdown(markdown)
        if chapter_title:
            blocks = drop_duplicate_heading(blocks, chapter_title)
        for block in blocks:
            self._render_block(block)
        return self

    def _add_runs(self, paragraph, text: str):
        for span in parse_inline(text or ""):
            run = paragraph.add_run(span.text)
            if span.kind == "code":
                self._apply_run_font(run, "Consolas", 10)
            else:
                self._apply_run_font(run, "宋体")
            if span.kind == "bold":
                run.bold = True
            elif span.kind == "italic":
                run.italic = True

    def _render_block(self, block):
        if block.kind == "heading":
            heading = self.document.add_heading(block.text, level=min(block.level, 3))
            for run in heading.runs:
                self._apply_run_font(run, "微软雅黑")
            return
        if block.kind == "paragraph":
            paragraph = self.document.add_paragraph()
            self._add_runs(paragraph, block.text)
            return
        if block.kind == "list":
            style = "List Number" if block.ordered else "List Bullet"
            for item in block.items:
                paragraph = self.document.add_paragraph(style=style)
                self._add_runs(paragraph, item)
            return
        if block.kind == "quote":
            paragraph = self.document.add_paragraph()
            paragraph.paragraph_format.left_indent = Cm(0.74)
            run_prefix = paragraph.add_run("“")
            self._apply_run_font(run_prefix, "宋体")
            self._add_runs(paragraph, block.text)
            return
        if block.kind == "code":
            self.add_code_block(block.text, block.language)
            return
        if block.kind == "hr":
            paragraph = self.document.add_paragraph("—" * 16)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def save(self, filename: str = None):
        if filename is None:
            filename = f"{self.book_title}.docx"

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / filename
        self.document.save(output_path)
        return output_path
