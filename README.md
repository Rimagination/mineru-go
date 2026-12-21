<p align="center">
  <img src="assets/readme/mineru-go.svg" alt="MinerU Go" width="116">
</p>

<div align="center">

# MinerU Go

**简体中文** · [English](./README.en.md)

<a id="中文"></a>

**用 MinerU 把 PDF、图片和 Office 文档转成 Markdown。** 阅读和摘要可以选轻量解析。需要表格、公式、图片或版面坐标时，选精准解析并保留 JSON。

**上传前**请确认文档可以发送到所选的 MinerU 服务，尤其是未公开稿件。

[快速开始](#快速开始) · [解析示例](#解析示例) · [输出结构](#输出结构) · [常见问题](#常见问题)

</div>

## 应该选择哪个 API？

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

## 快速开始

### 一句话安装

把下面这句话发给你的智能体：

```text
请安装这个技能 https://github.com/Rimagination/mineru-go
```

安装后，你可以让智能体使用 `mineru-go` 转换文档。若智能体的 Skill 安装器要求确认位置或权限，按它的提示确认即可。

附上一份允许上传的小型 PDF，发送下面的请求。

```text
请用 mineru-go 的轻量模式把这份 PDF 转成 Markdown。
如果文件不适用，先说明原因，等我决定是否切换到精准解析。
```

**预期结果**为 Markdown 正文和清单文件。先核对一页标题与段落顺序，如果还要提取插图或表格结构，请改用带有 API Token 的精准解析。

## 解析示例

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

## 输出结构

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

## 安全说明

- 不要把 API token 粘贴到聊天里。
- 不要提交 `.mineru_token`、`.env`、含 header 的日志或包含私密文档的输出归档。
- 优先使用 `--save-token`，它会隐藏输入且不打印 token。
- 避免把 token 写在命令行参数里，因为 shell 历史和进程列表可能暴露它。

## 进阶指南

### 兼容智能体

本仓库采用通用 Skill 结构：`SKILL.md` 负责告诉智能体何时使用、如何选择 API；`scripts/` 负责实际调用 MinerU API；`README.md` 面向用户说明安装和使用。

支持范围：

- Codex
- Claude Code
- OpenClaw
- Hermes
- 其他能从 GitHub 安装或读取 `SKILL.md` 的智能体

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

## 许可证

MIT

<a id="english"></a>

[Read in English →](./README.en.md)

## 作者名片

<p align="center">
  <a href="https://raw.githubusercontent.com/Rimagination/easygee/main/assets/readme/author-card.webp"><img src="https://raw.githubusercontent.com/Rimagination/easygee/main/assets/readme/author-card.webp" width="800" alt="川柏同学的名片，含 GitHub 账号 Rimagination 和微信二维码。点击查看原图。"></a>
</p>

## Star History

<p align="center">
  <a href="https://www.star-history.com/?repos=Rimagination%2Fmineru-go&amp;type=date&amp;legend=top-left">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Rimagination%2Fmineru-go&amp;type=date&amp;legend=top-left&amp;theme=dark">
      <img src="https://api.star-history.com/svg?repos=Rimagination%2Fmineru-go&amp;type=date&amp;legend=top-left&amp;theme=light" width="720" alt="GitHub Star 变化曲线 · Rimagination/mineru-go">
    </picture>
  </a>
</p>

[查看交互版 Star History](https://www.star-history.com/?repos=Rimagination%2Fmineru-go&type=date&legend=top-left)
