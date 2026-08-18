from pathlib import Path

from config import load_config
from generator.markdown import MarkdownGenerator
from generator.pdf import to_pdf_markup
from generator import BookGenerator


def _config(tmp_path: Path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "\n".join(
            [
                "output:",
                f"  directory: {tmp_path / 'output'}",
                "  formats:",
                "    - markdown",
                "checkpoint:",
                "  enabled: true",
                f"  directory: {tmp_path / 'checkpoint'}",
                "book:",
                "  title: 测试教材",
                "  author: Tester",
                "  version: '0.1'",
            ]
        ),
        encoding="utf-8",
    )
    return load_config(config_file)


def test_markdown_save(tmp_path: Path):
    cfg = _config(tmp_path)
    md = MarkdownGenerator(cfg)
    md.create_chapter("操作系统").append_content("进程是资源分配的基本单位。")
    path = md.save()
    text = path.read_text(encoding="utf-8")
    assert "# 测试教材" in text
    assert "## 操作系统" in text
    assert "进程是资源分配的基本单位。" in text


def test_pdf_markup_escapes_xml():
    assert to_pdf_markup("A < B & C") == "A &lt; B &amp; C"
    assert "<br/>" in to_pdf_markup("a\nb")


def test_generate_resumes_and_skips_finished(tmp_path: Path, monkeypatch):
    cfg = _config(tmp_path)
    generator = BookGenerator(cfg)
    generator.add_chapter("第一章").add_chapter("第二章")

    generator.checkpoint.save(
        current_chapter=1,
        current_task="Finished chapter 1",
        chapters=[
            {"title": "第一章", "content": "已生成"},
            {"title": "第二章", "content": None},
        ],
    )

    calls = []

    def fake_generate(prompt, system=None):
        calls.append(prompt)
        return "新生成内容"

    monkeypatch.setattr(generator.llm, "generate", fake_generate)
    generator.generate_all()

    assert len(calls) == 1
    assert generator.chapters[0]["content"] == "已生成"
    assert generator.chapters[1]["content"] == "新生成内容"

    outputs = generator.save_markdown()
    text = Path(outputs).read_text(encoding="utf-8")
    assert "已生成" in text
    assert "新生成内容" in text
