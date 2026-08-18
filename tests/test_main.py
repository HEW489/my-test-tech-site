from main import main, parse_args


def test_parse_chapters():
    args = parse_args(["--chapter", "操作系统", "--chapter", "计算机网络"])
    assert args.chapters == ["操作系统", "计算机网络"]


def test_parse_limit():
    args = parse_args(["--limit", "1"])
    assert args.limit == 1


def test_main_without_chapters(tmp_path, caplog):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "\n".join(
            [
                "logging:",
                f"  file: {tmp_path / 'app.log'}",
                "  level: INFO",
                "  format: '%(message)s'",
                "book:",
                "  chapters: []",
            ]
        ),
        encoding="utf-8",
    )
    assert main(["--config", str(config_file)]) == 0
