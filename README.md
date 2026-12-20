# MinerU Go

[中文](#中文) | [English](#english)

**用 MinerU 把 PDF、图片和 Office 文档转成 Markdown。** 阅读和摘要可以选轻量解析。需要表格、公式、图片或版面坐标时，选精准解析并保留 JSON。

**Convert PDFs to Markdown with the MinerU API.** Use the lightweight route for text summaries. Choose structured parsing when you need JSON, figure assets, table structure or page coordinates for RAG and slide generation.

文件会发送到所选的 MinerU 服务。处理未公开稿件前，请先确认可以上传。Check that you have permission to send the document to the service.

## 中文

MinerU Go 是一个面向多种智能体的 Skill 包，适用于 Codex、Claude Code、OpenClaw、Hermes 等支持安装 GitHub Skill 的智能体。它内置 Python 辅助脚本，用于通过 MinerU API 转换 PDF、图片、Office 文档等资料。

它支持两种常见需求：

- **快速 Markdown**：只想阅读、总结、预览正文时，优先使用 Agent 轻量 API。
- **完整结构化解析**：需要 Markdown、JSON、版面结构、图片资产、表格/公式信息、RAG 或 PPT 后处理时，使用精准解析 API。

最重要的一点：**Agent 轻量 API 只输出 Markdown。** 如果你需要 JSON、版面坐标、图片/资产索引或额外导出格式，请使用精准解析 API。

### 应该选择哪个 API？

| 你的需求 | 推荐模式 |
| --- | --- |
| 快速阅读、摘要、Markdown 预览 | Agent 轻量 API |
| 只要 Markdown，而且暂时没有 token | Agent 轻量 API |
| JSON sidecar、layout、model/content JSON | 精准解析 API |
| 提取图片、图表资产、资产索引 | 精准解析 API |
| 表格重建或程序化后处理 | 精准解析 API |
| RAG/PPT/easyslides 预处理，需要结构或资产 | 精准解析 API |
| DOCX/HTML/LaTeX 导出 | 精准解析 API |
| 不确定 | 先确认：快速 Markdown，还是完整结构化解析？ |

`--api-mode auto` 会根据命令参数推断安全路线：Markdown-only 且符合条件的任务可走 Agent；结构化需求会走 Precision。若用户需求不明确，请先决定输出产物，速度只是优化项，不是主契约。

### 一句话安装

把下面这句话发给你的智能体：

```text
帮我安装这个skill: https://github.com/Rimagination/mineru-go
```

安装后，你可以让智能体使用 `mineru-go` 转换文档。若智能体的 Skill 安装器要求确认位置或权限，按它的提示确认即可。

### 兼容智能体

本仓库采用通用 Skill 结构：`SKILL.md` 负责告诉智能体何时使用、如何选择 API；`scripts/` 负责实际调用 MinerU API；`README.md` 面向用户说明安装和使用。

支持范围：

- Codex
- Claude Code
- OpenClaw
- Hermes
- 其他能从 GitHub 安装或读取 `SKILL.md` 的智能体

### 直接使用脚本

脚本只依赖 Python 标准库。

要求：

- Python 3.10 或更新版本
- 能访问 `https://mineru.net`

从仓库根目录运行：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output"
```

### 快速 Markdown

强制使用 Agent 轻量 API：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output" --api-mode agent
```

Agent 模式：

- 不需要 token
- 适合较小、受支持的文件
- 输出 Markdown 和 manifest
- 不输出 JSON sidecar 或提取资产

### 完整结构化解析

强制使用精准解析 API：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output" --api-mode precision
```

Precision 模式：

- 需要 MinerU API token
- 输出 Markdown 和 JSON sidecar
- 在 API 返回资产时保留图片/图表文件
- 写入 manifest 和资产索引

### 自动路由

默认就是自动路由：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output" --api-mode auto
```

作为智能体 Skill 使用时，如果用户只说“转换一下”但没有说明要 Markdown 还是完整结构化结果，应该先问一句：

```text
你想要快速 Markdown-only 转换，还是包含 Markdown、JSON sidecar 和 assets 的完整结构化解析？
```

### 配置精准解析 API Token

精准解析 API 需要 token。Agent 轻量 API 不需要。

1. 打开 MinerU API 文档和 token 入口：

   <https://mineru.net/apiManage/docs?openApplyModal=true>

2. 登录后在 API 管理页面创建并复制 token。

3. 用隐藏输入保存一次：

```powershell
python .\scripts\mineru_api_convert.py --save-token
```

4. 不泄露 token 的情况下验证：

```powershell
python .\scripts\mineru_api_convert.py --check-token
```

脚本会把 token 保存为 Windows 用户级环境变量 `MINERU_API_TOKEN`。如果其他终端或智能体会话暂时看不到，重启对应进程即可。

手动 PowerShell 方式：

```powershell
[Environment]::SetEnvironmentVariable("MINERU_API_TOKEN", "YOUR_TOKEN", "User")
```

项目局部备用方式：

```powershell
Set-Content -NoNewline -Path .\.mineru_token -Value "YOUR_TOKEN"
```

如果使用 `.mineru_token`，请确保它是私有文件，并已被 git 忽略。

### 输出结构

Agent 模式：

```text
mineru-output/
  document/
    document.md
    mineru_manifest.json
    assets/
      index.json
      index.md
```

Precision 模式：

```text
mineru-output/
  document/
    document.md
    mineru_manifest.json
    json/
      *.json
    assets/
      figures/
      index.json
      index.md
  document_raw/
    ...
```

manifest 会记录 `api_mode`、主 Markdown 路径、JSON sidecar、资产路径，以及可用时的原始结果目录。

### 常用命令

转换并自动选择路线：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output"
```

英文论文：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output" --language en
```

简单页码范围：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output" --pages "1-10"
```

额外格式会强制使用 Precision：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output" --extra-formats docx,html
```

扫描件或图片型文档：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\scan.pdf" -o ".\mineru-output" --ocr
```

### 安全说明

- 不要把 API token 粘贴到聊天里。
- 不要提交 `.mineru_token`、`.env`、含 header 的日志或包含私密文档的输出归档。
- 优先使用 `--save-token`，它会隐藏输入且不打印 token。
- 避免把 token 写在命令行参数里，因为 shell 历史和进程列表可能暴露它。

### 常见问题

**Agent 模式没有 JSON？**

这是预期行为。Agent 轻量 API 只返回 Markdown。需要 JSON 或资产 sidecar 时请使用 `--api-mode precision`。

**Precision 模式提示缺少 token？**

运行：

```powershell
python .\scripts\mineru_api_convert.py --save-token
python .\scripts\mineru_api_convert.py --check-token
```

必要时重启终端或智能体会话。

**Auto 模式走了 Agent，但我需要结构化结果？**

重新运行：

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o ".\mineru-output" --api-mode precision
```

**PowerShell 读取含特殊字符路径的 manifest 失败？**

用 UTF-8 读取：

```powershell
Get-Content .\mineru_manifest.json -Raw -Encoding UTF8 | ConvertFrom-Json
```

### 运行测试

```powershell
python .\scripts\test_mineru_api_convert.py
```

测试是离线的，不会调用 MinerU API。

### 许可证

MIT

## English

MinerU Go is a multi-agent skill package for Codex, Claude Code, OpenClaw, Hermes, and other agents that can install GitHub skills. It includes a Python helper for converting documents with the MinerU API.

It supports two common workflows:

- **Fast Markdown**: use Agent Lightweight API when you only need readable text, summaries, or previews.
- **Full structured extraction**: use Precision API when you need Markdown, JSON sidecars, layout data, images/assets, table/formula information, or RAG/PPT post-processing.

The key rule: **Agent Lightweight API only outputs Markdown.** If you need JSON, layout coordinates, extracted figures, asset indexes, or extra formats, use Precision API.

### Which API Should I Use?

| What you need | Recommended mode |
| --- | --- |
| Quick reading, summarization, or Markdown preview | Agent Lightweight API |
| Markdown only, no token available | Agent Lightweight API |
| JSON sidecars, layout coordinates, model/content JSON | Precision API |
| Extracted images/assets or asset index | Precision API |
| Table reconstruction or programmatic post-processing | Precision API |
| RAG/PPT/easyslides preprocessing that needs structure or assets | Precision API |
| DOCX/HTML/LaTeX export | Precision API |
| You are unsure | Ask: fast Markdown or full structured extraction? |

`--api-mode auto` uses command-line flags to infer the safest route: Markdown-only eligible jobs can use Agent, while structure-heavy jobs use Precision. If the request is ambiguous, decide the output need first; speed is an optimization, not the main contract.

### One-Sentence Install

Send this sentence to your agent:

```text
帮我安装这个skill: https://github.com/Rimagination/mineru-go
```

After installation, ask your agent to use `mineru-go` for document conversion. If the agent asks for location or permission confirmation, follow its prompt.

### Compatible Agents

This repository uses a generic skill structure: `SKILL.md` tells the agent when and how to use the skill, `scripts/` performs MinerU API calls, and `README.md` explains installation and usage for humans.

Supported targets include:

- Codex
- Claude Code
- OpenClaw
- Hermes
- other agents that can install GitHub skills or read `SKILL.md`

### Use The Helper Directly

The helper uses only Python standard-library modules.

Requirements:

- Python 3.10 or newer
- Network access to `https://mineru.net`

Run from the repository root:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output"
```

### Fast Markdown

Use Agent Lightweight API explicitly:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output" --api-mode agent
```

Agent mode:

- does not need a token
- supports supported small files
- outputs Markdown plus a manifest
- does not output JSON sidecars or extracted assets

### Full Structured Extraction

Use Precision API explicitly:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output" --api-mode precision
```

Precision mode:

- requires a MinerU API token
- outputs Markdown and JSON sidecars
- preserves extracted assets when the API returns them
- writes a manifest and asset indexes

### Automatic Routing

Auto mode is the default:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output" --api-mode auto
```

When using this as an agent skill, ambiguous requests should trigger one short question:

```text
Do you want a fast Markdown-only conversion, or full structured extraction with Markdown, JSON sidecars, and assets?
```

### Configure A Precision API Token

Precision API requires a token. Agent Lightweight API does not.

1. Open the MinerU API docs and token entry page:

   <https://mineru.net/apiManage/docs?openApplyModal=true>

2. Sign in and create/copy a token from the API management page.

3. Save it once with hidden input:

```powershell
python .\scripts\mineru_api_convert.py --save-token
```

4. Verify that the token is configured without printing it:

```powershell
python .\scripts\mineru_api_convert.py --check-token
```

The helper stores the token as the Windows user-level `MINERU_API_TOKEN`. If another terminal or agent session cannot see it immediately, restart that process.

Manual PowerShell alternative:

```powershell
[Environment]::SetEnvironmentVariable("MINERU_API_TOKEN", "YOUR_TOKEN", "User")
```

Project-local fallback:

```powershell
Set-Content -NoNewline -Path .\.mineru_token -Value "YOUR_TOKEN"
```

If you use `.mineru_token`, keep it private and ignored by git.

### Output Layout

Agent mode writes:

```text
mineru-output/
  document/
    document.md
    mineru_manifest.json
    assets/
      index.json
      index.md
```

Precision mode writes:

```text
mineru-output/
  document/
    document.md
    mineru_manifest.json
    json/
      *.json
    assets/
      figures/
      index.json
      index.md
  document_raw/
    ...
```

The manifest records the route used in `api_mode`, the primary Markdown path, JSON sidecars, asset paths, and raw result directory when available.

### Common Commands

Check routing and conversion:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output"
```

Convert English academic papers:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output" --language en
```

Convert a simple page range:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output" --pages "1-10"
```

Request extra formats, which forces Precision:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\paper.pdf" -o ".\mineru-output" --extra-formats docx,html
```

Use OCR for scanned or image-only documents:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\scan.pdf" -o ".\mineru-output" --ocr
```

### Security Notes

- Do not paste API tokens into chat.
- Do not commit `.mineru_token`, `.env`, logs containing headers, or output archives containing private documents.
- Prefer `--save-token`; it hides input and does not print the token.
- Avoid command-line token literals because shell history and process listings can expose them.

### Troubleshooting

**Agent mode produced no JSON**

That is expected. Agent Lightweight API returns Markdown only. Use `--api-mode precision` for JSON and asset sidecars.

**Precision mode says the token is missing**

Run:

```powershell
python .\scripts\mineru_api_convert.py --save-token
python .\scripts\mineru_api_convert.py --check-token
```

Restart your terminal or agent session if needed.

**Auto mode chose Agent but you needed structure**

Re-run with:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o ".\mineru-output" --api-mode precision
```

**PowerShell cannot open manifest paths with special characters**

Read JSON as UTF-8:

```powershell
Get-Content .\mineru_manifest.json -Raw -Encoding UTF8 | ConvertFrom-Json
```

### Run Tests

```powershell
python .\scripts\test_mineru_api_convert.py
```

The tests are offline and do not call the MinerU API.

### License

MIT
