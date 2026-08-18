from generator.mdblocks import drop_duplicate_heading, parse_inline, parse_markdown


SAMPLE = """
# 操作系统

这是**加粗**和*斜体*以及`code`。

## 核心知识点

- 进程
- 线程

1. 第一点
2. 第二点

> 引用内容

```python
print("hi")
```

---

普通段落。
""".strip()


def test_parse_markdown_blocks():
    blocks = parse_markdown(SAMPLE)
    kinds = [block.kind for block in blocks]
    assert kinds == [
        "heading",
        "paragraph",
        "heading",
        "list",
        "list",
        "quote",
        "code",
        "hr",
        "paragraph",
    ]
    assert blocks[0].level == 1
    assert blocks[0].text == "操作系统"
    assert blocks[3].items == ["进程", "线程"]
    assert blocks[4].ordered is True
    assert "print" in blocks[6].text


def test_parse_inline_styles():
    spans = parse_inline("这是**加粗**和*斜体*以及`code`。")
    kinds = [span.kind for span in spans]
    texts = [span.text for span in spans]
    assert kinds == ["text", "bold", "text", "italic", "text", "code", "text"]
    assert texts[1] == "加粗"
    assert texts[3] == "斜体"
    assert texts[5] == "code"


def test_drop_duplicate_heading():
    blocks = parse_markdown("# 操作系统\n\n正文")
    rest = drop_duplicate_heading(blocks, "操作系统")
    assert rest[0].kind == "paragraph"
    assert rest[0].text == "正文"
