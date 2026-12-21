<p align="center">
  <img src="assets/readme/mineru-go.svg" alt="MinerU Go" width="116">
</p>

<div align="center">

# MinerU Go

[简体中文](./README.md) · **English**

**Convert PDFs to Markdown with the MinerU API.** Use the lightweight route for text summaries. Choose structured parsing when you need JSON, figure assets, table structure or page coordinates for RAG and slide generation.

**Before uploading**, confirm that you may send the document to the selected MinerU service. This matters especially for unpublished manuscripts.

[Quick start](#quick-start) · [Examples](#examples) · [Output layout](#output-layout) · [Troubleshooting](#troubleshooting)

</div>

## Which API Should I Use?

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

## Quick Start

### One-Sentence Install

Send this sentence to your agent:

```text
Install the skill at https://github.com/Rimagination/mineru-go
```

After installation, ask your agent to use `mineru-go` for document conversion. If the agent asks for location or permission confirmation, follow its prompt.

Attach a small PDF that you are authorized to upload, then try the following request.

```text
Use the lightweight mineru-go mode to convert this PDF to Markdown.
If it is ineligible, explain why and ask me before switching to Precision.
```

**Expected output** includes the Markdown text and a manifest. Compare one page of headings and paragraphs with the original. For figures or structured tables, use Precision with an API token.

## Examples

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

## Output Layout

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

## Security Notes

- Do not paste API tokens into chat.
- Do not commit `.mineru_token`, `.env`, logs containing headers, or output archives containing private documents.
- Prefer `--save-token`; it hides input and does not print the token.
- Avoid command-line token literals because shell history and process listings can expose them.

## Advanced Usage

### Compatible Agents

This repository uses a generic skill structure: `SKILL.md` tells the agent when and how to use the skill, `scripts/` performs MinerU API calls, and `README.md` explains installation and usage for humans.

Supported targets include:

- Codex
- Claude Code
- OpenClaw
- Hermes
- other agents that can install GitHub skills or read `SKILL.md`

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

## License

MIT

## About the author

<p align="center">
  <a href="https://raw.githubusercontent.com/Rimagination/easygee/main/assets/readme/author-card.webp"><img src="https://raw.githubusercontent.com/Rimagination/easygee/main/assets/readme/author-card.webp" width="800" alt="Contact card for 川柏同学 with GitHub handle Rimagination and a WeChat QR code. Open the full-size image."></a>
</p>

## Star History

<p align="center">
  <a href="https://www.star-history.com/?repos=Rimagination%2Fmineru-go&amp;type=date&amp;legend=top-left">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Rimagination%2Fmineru-go&amp;type=date&amp;legend=top-left&amp;theme=dark">
      <img src="https://api.star-history.com/svg?repos=Rimagination%2Fmineru-go&amp;type=date&amp;legend=top-left&amp;theme=light" width="720" alt="GitHub star history for Rimagination/mineru-go">
    </picture>
  </a>
</p>

[Open the interactive Star History chart](https://www.star-history.com/?repos=Rimagination%2Fmineru-go&type=date&legend=top-left)
