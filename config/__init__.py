from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional
import os
import yaml


@dataclass
class ModelConfig:
    provider: str = "openai"
    name: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 4096


@dataclass
class EndpointConfig:
    url: str = "https://api.openai.com/v1/chat/completions"
    api_key: str = ""
    timeout: int = 60
    max_retries: int = 3


@dataclass
class OutputConfig:
    formats: List[str] = field(default_factory=lambda: ["markdown", "word", "pdf"])
    directory: str = "./output"


@dataclass
class BookConfig:
    title: str = "软考教材"
    author: str = "AI Generated"
    version: str = "1.0.0"
    chapters: List[str] = field(default_factory=list)


@dataclass
class CheckpointConfig:
    enabled: bool = True
    directory: str = "./checkpoint"
    interval: int = 10


@dataclass
class PathsConfig:
    generator: str = "./generator"
    config: str = "./config"
    template: str = "./template"
    prompt: str = "./prompt"
    books: str = "./books"


@dataclass
class LoggingConfig:
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: str = "./output/app.log"


@dataclass
class Config:
    model: ModelConfig = field(default_factory=ModelConfig)
    endpoint: EndpointConfig = field(default_factory=EndpointConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    book: BookConfig = field(default_factory=BookConfig)
    checkpoint: CheckpointConfig = field(default_factory=CheckpointConfig)
    paths: PathsConfig = field(default_factory=PathsConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)


def load_config(config_path: Optional[Path] = None) -> Config:
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config.yaml"

    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    endpoint_data = dict(data.get("endpoint", {}) or {})
    env_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("LLM_API_KEY")
    if env_key:
        endpoint_data["api_key"] = env_key

    return Config(
        model=ModelConfig(**(data.get("model") or {})),
        endpoint=EndpointConfig(**endpoint_data),
        output=OutputConfig(**(data.get("output") or {})),
        book=BookConfig(**(data.get("book") or {})),
        checkpoint=CheckpointConfig(**(data.get("checkpoint") or {})),
        paths=PathsConfig(**(data.get("paths") or {})),
        logging=LoggingConfig(**(data.get("logging") or {})),
    )
