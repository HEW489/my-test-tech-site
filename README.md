# SoftExam-AI

软考教材生成器：按章节调用 LLM，输出 Markdown / Word / PDF，并支持断点续跑。

## 快速开始

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
python main.py --chapter 操作系统概述 --chapter 计算机网络
```

也可在 `config.yaml` 的 `book.chapters` 中列出章节标题后直接运行 `python main.py`。

API Key 优先读取环境变量 `OPENAI_API_KEY` 或 `LLM_API_KEY`，避免把密钥写进配置文件。

## 配置要点

- `endpoint.url` 使用完整 Chat Completions 地址（例如 `https://api.openai.com/v1/chat/completions`）
- `endpoint.timeout` / `endpoint.max_retries` 控制请求超时和失败重试
- `checkpoint.directory` 保存已生成章节，中断后再次运行会从失败章节继续
