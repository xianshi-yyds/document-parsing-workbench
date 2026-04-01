# MinerU Interface Routing

Based on the MinerU API docs page read on 2026-04-01:

- API docs: <https://mineru.net/apiManage/docs>

## 1. Lightweight Agent API

Use for fast agent workflows and Markdown output.

- No token required
- Endpoints:
  - `POST https://mineru.net/api/v1/agent/parse/url`
  - `POST https://mineru.net/api/v1/agent/parse/file`
  - `GET https://mineru.net/api/v1/agent/parse/{task_id}`
- Limits:
  - max 10 MB
  - max 20 pages
  - one file per request
- Output:
  - `markdown_url` only
- File types:
  - PDF
  - images
  - `docx`
  - `pptx`
  - `xls`
  - `xlsx`
- Notes:
  - no HTML support
  - subject to per-IP rate limiting
  - local upload uses signed PUT upload

## 2. Standard Parse API

Use for higher quality parsing or bigger workloads.

- Token required via `Authorization: Bearer <token>`
- Endpoints:
  - `POST https://mineru.net/api/v4/extract/task`
  - `GET https://mineru.net/api/v4/extract/task/{task_id}`
  - docs also mention batch endpoint `POST /api/v4/file-urls/batch`
- Limits:
  - max 200 MB
  - max 600 pages
- Output:
  - zip package with Markdown and JSON
  - optional `docx`, `html`, `latex`
- Models:
  - `pipeline`
  - `vlm`
  - `MinerU-HTML`
- Notes:
  - submit by URL, not raw file upload
  - HTML parsing requires `MinerU-HTML`

## Practical Selection

- Need Markdown fast and file is small: lightweight Agent API
- Need better parsing quality or result zip: standard Parse API
