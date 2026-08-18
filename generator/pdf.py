from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os


FONT_CANDIDATES = {
    "heading": [
        ("SimHei", "simhei.ttf"),
        ("MicrosoftYaHei", "msyh.ttc"),
        ("WenQuanYiMicroHei", "wqy-microhei.ttc"),
        ("WenQuanYiZenHei", "wqy-zenhei.ttc"),
        ("NotoSansCJK", "NotoSansCJK-Regular.ttc"),
        ("NotoSansSC", "NotoSansSC-Regular.otf"),
    ],
    "body": [
        ("SimSun", "simsun.ttc"),
        ("SimSun", "simsun.ttf"),
        ("WenQuanYiZenHei", "wqy-zenhei.ttc"),
        ("WenQuanYiMicroHei", "wqy-microhei.ttc"),
        ("NotoSerifSC", "NotoSerifSC-Regular.otf"),
        ("NotoSansSC", "NotoSansSC-Regular.otf"),
        ("NotoSansCJK", "NotoSansCJK-Regular.ttc"),
    ],
}

FONT_SEARCH_DIRS = [
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
    "/Library/Fonts",
    "/System/Library/Fonts",
    "/usr/share/fonts/truetype/wqy",
    "/usr/share/fonts/truetype/noto",
    "/usr/share/fonts/opentype/noto",
    "/usr/share/fonts/truetype/droid",
    "/usr/share/fonts",
]


def to_pdf_markup(text: str) -> str:
    return escape(text or "").replace("\n", "<br/>")


class PDFGenerator:
    _font_cache = None

    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.output.directory) / "pdf"
        self.book_title = config.book.title
        self.book_author = config.book.author
        self.book_version = config.book.version
        heading_font, body_font = self._register_fonts()
        self.heading_font = heading_font
        self.body_font = body_font
        self.styles = self._build_styles()
        self.elements = []
        self.toc_entries = []

    @classmethod
    def _register_fonts(cls):
        if cls._font_cache is not None:
            return cls._font_cache

        registered = set(pdfmetrics.getRegisteredFontNames())

        def resolve(role: str, fallback: str) -> str:
            for font_name, file_name in FONT_CANDIDATES[role]:
                if font_name in registered:
                    return font_name
                path = _find_font(file_name)
                if not path:
                    continue
                try:
                    pdfmetrics.registerFont(TTFont(font_name, path))
                    registered.add(font_name)
                    return font_name
                except Exception:
                    continue
            return fallback

        heading = resolve("heading", "Helvetica-Bold")
        body = resolve("body", "Times-Roman")
        cls._font_cache = (heading, body)
        return cls._font_cache

    def _build_styles(self):
        return {
            "h1": ParagraphStyle(
                "BookHeading1",
                fontName=self.heading_font,
                fontSize=16,
                leading=24,
                alignment=TA_CENTER,
                spaceAfter=12,
            ),
            "h2": ParagraphStyle(
                "BookHeading2",
                fontName=self.heading_font,
                fontSize=14,
                leading=20,
                alignment=TA_LEFT,
                spaceBefore=8,
                spaceAfter=6,
            ),
            "body": ParagraphStyle(
                "BookBody",
                fontName=self.body_font,
                fontSize=11,
                leading=18,
                alignment=TA_LEFT,
                firstLineIndent=22,
            ),
            "title": ParagraphStyle(
                "BookTitle",
                fontName=self.heading_font,
                fontSize=22,
                leading=32,
                alignment=TA_CENTER,
            ),
            "meta": ParagraphStyle(
                "BookMeta",
                fontName=self.body_font,
                fontSize=10,
                leading=16,
                alignment=TA_CENTER,
            ),
            "toc1": ParagraphStyle(
                "BookTOC1",
                fontName=self.heading_font,
                fontSize=12,
                leading=16,
                alignment=TA_LEFT,
            ),
            "toc2": ParagraphStyle(
                "BookTOC2",
                fontName=self.heading_font,
                fontSize=11,
                leading=14,
                alignment=TA_LEFT,
                leftIndent=20,
            ),
        }

    def add_heading1(self, text: str):
        self.elements.append(Paragraph(to_pdf_markup(text), self.styles["h1"]))
        self.elements.append(Spacer(1, 12))
        self.toc_entries.append((0, text))
        return self

    def add_heading2(self, text: str):
        self.elements.append(Paragraph(to_pdf_markup(text), self.styles["h2"]))
        self.elements.append(Spacer(1, 6))
        self.toc_entries.append((1, text))
        return self

    def add_paragraph(self, text: str):
        self.elements.append(Paragraph(to_pdf_markup(text), self.styles["body"]))
        self.elements.append(Spacer(1, 8))
        return self

    def add_page_break(self):
        self.elements.append(PageBreak())
        return self

    def save(self, filename: str = None):
        if filename is None:
            filename = f"{self.book_title}.pdf"

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / filename

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=50,
            rightMargin=50,
            topMargin=50,
            bottomMargin=50,
        )

        cover = [
            Spacer(1, 100),
            Paragraph(to_pdf_markup(self.book_title), self.styles["title"]),
            Spacer(1, 20),
            Paragraph(to_pdf_markup(f"作者：{self.book_author}"), self.styles["meta"]),
            Paragraph(to_pdf_markup(f"版本：{self.book_version}"), self.styles["meta"]),
            Spacer(1, 100),
        ]

        toc_page = [
            Spacer(1, 50),
            Paragraph("目录", self.styles["title"]),
            Spacer(1, 30),
        ]
        for level, text in self.toc_entries:
            style = self.styles["toc1"] if level == 0 else self.styles["toc2"]
            toc_page.append(Paragraph(to_pdf_markup(text), style))

        story = cover + [PageBreak()] + toc_page + [PageBreak()] + self.elements
        doc.build(story)
        return output_path


def _find_font(file_name: str):
    for directory in FONT_SEARCH_DIRS:
        candidate = Path(directory) / file_name
        if candidate.is_file():
            return str(candidate)
    return None
