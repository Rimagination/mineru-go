# MinerU Go

MinerU Go is a Codex skill and Python helper for converting documents with the MinerU API.

It is designed for two common workflows:

- Fast Markdown conversion when you only need readable text.
- Full structured extraction when you need Markdown, JSON sidecars, layout data, images/assets, or downstream RAG/PPT processing.

The important rule: **Agent Lightweight API only outputs Markdown.** If you need JSON, layout coordinates, extracted figures, asset indexes, or extra formats, use Precision API.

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
| You are unsure | Ask the user: fast Markdown or full structured extraction |

`--api-mode auto` uses command-line flags to infer the safest route: Markdown-only eligible jobs can use Agent, while structure-heavy jobs use Precision. If the request is ambiguous, decide the output need first; speed is an optimization, not the main contract.

## Install

### Use As A Codex Skill

Clone this repository into your Codex skills directory:

```powershell
git clone https://github.com/Rimagination/mineru-go.git "$env:USERPROFILE\.codex\skills\mineru-go"
```

Then start a new Codex session and ask for `$mineru-go`, or let Codex load it when you request MinerU document conversion.

### Use The Helper Directly

The helper uses only Python standard-library modules.

Requirements:

- Python 3.10 or newer
- Network access to `https://mineru.net`

Run from the repository root:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o "C:\path\mineru-output"
```

## Quick Start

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

Auto mode uses Agent only when Markdown-only output is acceptable and the file is eligible for the lightweight API. It uses Precision for structured output needs, complex page ranges, extra formats, unsupported file types, larger files, or lightweight API fallback conditions.

When using this as a Codex skill, ambiguous requests should trigger one short question:

```text
Do you want a fast Markdown-only conversion, or full structured extraction with Markdown, JSON sidecars, and assets?
```

## Configure A Precision API Token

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

The helper stores the token as the Windows user-level `MINERU_API_TOKEN`. If another terminal or Codex session cannot see it immediately, restart that process.

Manual PowerShell alternative:

```powershell
[Environment]::SetEnvironmentVariable("MINERU_API_TOKEN", "YOUR_TOKEN", "User")
```

Project-local fallback:

```powershell
Set-Content -NoNewline -Path .\.mineru_token -Value "YOUR_TOKEN"
```

If you use `.mineru_token`, keep it private and ignored by git.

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

## Common Commands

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

## Security Notes

- Do not paste API tokens into chat.
- Do not commit `.mineru_token`, `.env`, logs containing headers, or output archives containing private documents.
- Prefer `--save-token`; it hides input and does not print the token.
- Avoid command-line token literals because shell history and process listings can expose them.
- The helper prints non-secret status and manifest paths only.

## Troubleshooting

### Agent mode produced no JSON

That is expected. Agent Lightweight API returns Markdown only. Use `--api-mode precision` for JSON and asset sidecars.

### Precision mode says the token is missing

Run:

```powershell
python .\scripts\mineru_api_convert.py --save-token
python .\scripts\mineru_api_convert.py --check-token
```

Restart your terminal or Codex session if needed.

### Auto mode chose Agent but you needed structure

Re-run with:

```powershell
python .\scripts\mineru_api_convert.py "C:\path\document.pdf" -o ".\mineru-output" --api-mode precision
```

### PowerShell cannot open manifest paths with special characters

Read JSON as UTF-8:

```powershell
Get-Content .\mineru_manifest.json -Raw -Encoding UTF8 | ConvertFrom-Json
```

## Run Tests

```powershell
python .\scripts\test_mineru_api_convert.py
```

The tests are offline and do not call the MinerU API.

## License

MIT
