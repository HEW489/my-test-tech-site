from pathlib import Path

from config import load_config
from generator.pdf import PDFGenerator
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
