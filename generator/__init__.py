import logging

from generator.llm import LLM
from generator.markdown import MarkdownGenerator
from generator.word import WordGenerator
from generator.pdf import PDFGenerator
from generator.checkpoint import Checkpoint
from prompt import load_prompt

logger = logging.getLogger(__name__)

DEFAULT_WORD_COUNT = "2000"


class BookGenerator:
    def __init__(self, config):
        self.config = config
        self.llm = LLM(config)
        self.checkpoint = Checkpoint(config)
        self.chapters = []
        self._system_prompt = load_prompt("system")
        self._chapter_prompt = load_prompt("chapter")

    def add_chapter(self, title: str, content: str = None):
        self.chapters.append({"title": title, "content": content})
        return self

    def generate_chapter_content(self, chapter_index: int) -> str:
        chapter = self.chapters[chapter_index]
        topic = chapter["title"]
        chapter_prompt = (
            self._chapter_prompt
            .replace("{{topic}}", topic)
            .replace("{{word_count}}", DEFAULT_WORD_COUNT)
        )
        logger.info("Generating chapter %s: %s", chapter_index + 1, topic)
        content = self.llm.generate(chapter_prompt, system=self._system_prompt)
        self.chapters[chapter_index]["content"] = content
        return content

    def _restore_checkpoint(self) -> int:
        if not self.config.checkpoint.enabled:
            return 0
        state = self.checkpoint.resume()
        saved_chapters = state.get("chapters") or []
        if saved_chapters:
            if not self.chapters:
                self.chapters = saved_chapters
            else:
                for i, saved in enumerate(saved_chapters):
                    if i < len(self.chapters) and saved.get("content"):
                        self.chapters[i]["content"] = saved["content"]
                        if saved.get("title") and not self.chapters[i].get("title"):
                            self.chapters[i]["title"] = saved["title"]
        return int(state.get("chapter") or 0)

    def generate_all(self):
        start_chapter = self._restore_checkpoint()
        if start_chapter:
            logger.info("Resuming from chapter %s", start_chapter + 1)

        for i in range(start_chapter, len(self.chapters)):
            self.checkpoint.save(
                current_chapter=i,
                current_task=f"Generating chapter {i + 1}",
                chapters=self.chapters,
            )
            content = self.generate_chapter_content(i)
            preview = (content or "")[:100]
            self.checkpoint.add_progress(i, preview)
            self.checkpoint.save(
                current_chapter=i + 1,
                current_task=f"Finished chapter {i + 1}",
                chapters=self.chapters,
            )

        self.checkpoint.save(
            current_chapter=len(self.chapters),
            current_task="Generation complete",
            chapters=self.chapters,
        )
        return self

    def save_markdown(self, filename: str = None):
        md = MarkdownGenerator(self.config)
        for chapter in self.chapters:
            if chapter["content"]:
                md.create_chapter(chapter["title"]).append_content(chapter["content"])
        return md.save(filename)

    def save_word(self, filename: str = None):
        wg = WordGenerator(self.config)
        populated = [chapter for chapter in self.chapters if chapter["content"]]
        for index, chapter in enumerate(populated):
            wg.add_markdown(chapter["content"], chapter_title=chapter["title"])
            if index < len(populated) - 1:
                wg.add_page_break()
        return wg.save(filename)

    def save_pdf(self, filename: str = None):
        pg = PDFGenerator(self.config)
        populated = [chapter for chapter in self.chapters if chapter["content"]]
        for index, chapter in enumerate(populated):
            pg.add_markdown(chapter["content"], chapter_title=chapter["title"])
            if index < len(populated) - 1:
                pg.add_page_break()
        return pg.save(filename)

    def generate(self):
        self.generate_all()
        outputs = []
        formats = set(self.config.output.formats)
        if "markdown" in formats:
            outputs.append(self.save_markdown())
        if "word" in formats:
            outputs.append(self.save_word())
        if "pdf" in formats:
            outputs.append(self.save_pdf())
        return outputs
