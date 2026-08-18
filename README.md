# SoftExam-AI

软考软件设计师教材生成器：按章节调用 LLM，输出 Markdown / Word / PDF，并支持断点续跑。

## 快速开始

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
python main.py --limit 1
```

`config.yaml` 已包含软件设计师 12 章大纲。首次建议 `--limit 1` 试跑，确认模型和输出无误后再生成全书：

```bash
python main.py
```

也可以临时覆盖章节：

```bash
python main.py --chapter 操作系统 --chapter 计算机网络
```

API Key 优先读取环境变量 `OPENAI_API_KEY` 或 `LLM_API_KEY`，不要把密钥写进配置文件。

## 配置要点

- `book.chapters` 为默认大纲
- `endpoint.url` 使用完整 Chat Completions 地址
- `endpoint.timeout` / `endpoint.max_retries` 控制请求超时和失败重试
- `checkpoint.directory` 保存已生成章节，中断后再次运行会从失败章节继续
- Word / PDF 会按 Markdown 标题、列表、代码块和加粗/斜体渲染，而不是把 `##` 当纯文本
