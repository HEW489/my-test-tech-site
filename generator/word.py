from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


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
        style = self.document.styles["Heading 1"]
        font = style.font
        font.name = "微软雅黑"
        font.size = Pt(16)
        font.bold = True

        style = self.document.styles["Heading 2"]
        font = style.font
        font.name = "微软雅黑"
        font.size = Pt(14)
        font.bold = True

        style = self.document.styles["Normal"]
        font = style.font
        font.name = "宋体"
        font.size = Pt(11)
        style.paragraph_format.line_spacing = 1.5

    def _add_cover(self):
        title = self.document.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run(self.book_title)
        run.bold = True
        run.font.size = Pt(22)
        run.font.name = "微软雅黑"

        meta = self.document.add_paragraph()
        meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        meta.add_run(f"作者：{self.book_author}\n版本：{self.book_version}")
        self.document.add_page_break()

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
        run.font.name = "Consolas"
        run.font.size = Pt(10)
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

    def save(self, filename: str = None):
        if filename is None:
            filename = f"{self.book_title}.docx"

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / filename
        self.document.save(output_path)
        return output_path
