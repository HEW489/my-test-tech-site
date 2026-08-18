from pathlib import Path

from docx import Document

from config import load_config
from generator.pdf import PDFGenerator, inline_to_pdf
from generator.word import WordGenerator


def _config(tmp_path: Path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "\n".join(
            [
                "output:",
                f"  directory: {tmp_path / 'output'}",
                "book:",
                "  title: 测试教材",
                "  author: Tester",
                "  version: '0.1'",
            ]
        ),
        encoding="utf-8",
    )
    return load_config(config_file)


def test_pdf_save_with_special_chars(tmp_path: Path):
    pdf = PDFGenerator(_config(tmp_path))
    pdf.add_heading1("操作系统 <核心>")
    pdf.add_paragraph("A < B & C\n第二行")
    path = pdf.save()
    assert path.exists()
    assert path.stat().st_size > 0


def test_word_save_splits_paragraphs(tmp_path: Path):
    word = WordGenerator(_config(tmp_path))
    word.add_heading1("计算机网络")
    word.add_paragraph("第一段。\n\n第二段。")
    path = word.save()
    assert path.exists()
    assert path.stat().st_size > 0


def test_inline_to_pdf_wraps_styles():
    markup = inline_to_pdf("A **B** C")
    assert "<b>B</b>" in markup
    assert "A " in markup


def test_word_renders_markdown_structure(tmp_path: Path):
    markdown = """
# 操作系统

进程是**资源分配**的基本单位。

- 进程
- 线程

```python
print(1)
```
""".strip()
    word = WordGenerator(_config(tmp_path))
    word.add_markdown(markdown, chapter_title="操作系统")
    path = word.save()
    doc = Document(path)
    texts = [paragraph.text for paragraph in doc.paragraphs]
    heading1 = [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]
    bullets = [p.text for p in doc.paragraphs if p.style.name == "List Bullet"]
    assert heading1.count("操作系统") == 1
    assert any("资源分配" in text for text in texts)
    assert "进程" in bullets
    assert "线程" in bullets
    assert any("print(1)" in text for text in texts)


def test_pdf_renders_markdown(tmp_path: Path):
    pdf = PDFGenerator(_config(tmp_path))
    pdf.add_markdown(
        "# 操作系统\n\n这是**重点**。\n\n- A\n- B\n\n```\nx = 1\n```",
        chapter_title="操作系统",
    )
    path = pdf.save()
    assert path.exists()
    assert path.stat().st_size > 0

