from pathlib import Path


class TemplateManager:
    def __init__(self, template_path: Path):
        self.template_path = Path(template_path)

    def load_template(self, template_name: str) -> str:
        template_file = self.template_path / template_name
        if template_file.exists():
            return template_file.read_text(encoding="utf-8")
        return ""

    def list_templates(self):
        if not self.template_path.exists():
            return []
        return [f.name for f in self.template_path.glob("*.md")]
