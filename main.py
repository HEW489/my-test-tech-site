import argparse
import logging
import sys
from pathlib import Path

from config import load_config
from generator import BookGenerator


def setup_logging(config):
    log_level = config.logging.level
    log_format = config.logging.format
    log_file = config.logging.file

    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="SoftExam-AI 软考教材生成器")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).parent / "config.yaml",
        help="配置文件路径",
    )
    parser.add_argument(
        "--chapter",
        action="append",
        dest="chapters",
        default=[],
        help="要生成的章节标题，可重复传入",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="只生成前 N 章，适合先试跑一章",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    config = load_config(args.config)
    setup_logging(config)

    logger = logging.getLogger(__name__)
    logger.info("SoftExam-AI 启动")
    logger.info("配置文件: %s", args.config)
    logger.info("输出目录: %s", config.output.directory)
    logger.info("模型: %s", config.model.name)

    generator = BookGenerator(config)
    chapters = args.chapters or list(config.book.chapters)
    if args.limit is not None:
        chapters = chapters[: args.limit]
    for title in chapters:
        generator.add_chapter(title)

    if not generator.chapters:
        logger.warning(
            "没有章节可生成。请在 config.yaml 的 book.chapters 中配置，或使用 --chapter"
        )
        return 0

    logger.info("开始生成 %s 章", len(generator.chapters))
    outputs = generator.generate()
    for path in outputs:
        logger.info("已输出: %s", path)
    logger.info("SoftExam-AI 完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
