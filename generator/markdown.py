from pathlib import Path


class MarkdownGenerator:
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.output.directory)
        self.book_title = config.book.title
        self.book_author = config.book.author
        self.book_version = config.book.version
        self.chapters = []
        self.current_chapter = None

    def create_chapter(self, title: str):
        chapter = {"title": title, "content": []}
        self.chapters.append(chapter)
        self.current_chapter = chapter
        return self

    def append_content(self, content: str):
        if self.current_chapter:
            self.current_chapter["content"].append(content)
        return self

    def save(self, filename: str = None):
        if filename is None:
            filename = f"{self.book_title}.md"

        output_path = self.output_dir / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        parts = [
            f"# {self.book_title}",
            "",
            f"**作者**: {self.book_author}",
            f"**版本**: {self.book_version}",
            "",
            "---",
            "",
        ]

        for chapter in self.chapters:
            parts.append(f"## {chapter['title']}")
            parts.append("")
            parts.extend(chapter["content"])
            parts.append("")
            parts.append("")

        output_path.write_text("\n".join(parts), encoding="utf-8")
        return output_path
