---
name: document-parsing-workbench
description: Parse PDFs, Office files, images, and HTML into Markdown or structured outputs. Use when a user wants to convert documents, choose between a full parse API and a lightweight agent API, or download parsing results locally.
---

# Document Parsing Workbench

Use this skill when the task is document parsing through the bundled web-backed parsing workflow.

This version intentionally excludes KIE pipeline workflow support and focuses only on the two parsing APIs.

## What This Skill Covers

MinerU capabilities in this skill are organized around user-facing jobs:

1. Turn a document into Markdown
2. Parse a document into structured outputs
3. Upload a local file and get parsing results back
4. Parse a remote URL directly
5. Parse HTML pages with MinerU
6. Download parsing results to local files

Read [references/all-capabilities.md](references/all-capabilities.md) first when the user asks "MinerU can do what?" or when you need a complete feature inventory before choosing an interface.
Read [references/user-facing-capabilities.md](references/user-facing-capabilities.md) first when you want to map a user's request to a concrete MinerU action.

## User-Facing Capabilities

### 1. Turn A Document Into Markdown

This is the most common user goal.

It supports:

- PDF to Markdown
- image to Markdown
- Office document to Markdown
- HTML to Markdown through the standard API
- fast small-file Markdown extraction through the lightweight API

### 2. Parse A Document Into Structured Outputs

This covers users who want more than plain Markdown.

It supports:

- Markdown plus JSON result packages
- layout-aware parse results
- table-aware parsing
- formula-aware parsing
- richer packaged outputs through the standard API zip result

### 3. Parse A Remote File URL Directly

This covers users who already have a public document URL.

It supports:

- direct URL submission to the lightweight API
- direct URL submission to the standard API
- asynchronous task creation and polling

### 4. Upload A Local File And Parse It

This covers users working from local files.

It supports:

- local file upload through the lightweight signed-upload flow
- downloading the final Markdown file locally

Note:

- the standard parse API does not directly upload local files; it expects a URL

### 5. Parse HTML Pages

This is a standard-API-only capability.

It supports:

- HTML parsing with `MinerU-HTML`
- returning packaged parse results for HTML sources

### 6. Choose Parsing Quality And Output Shape

This covers users who care about result fidelity and export format.

It supports:

- `pipeline` model
- `vlm` model
- `MinerU-HTML` model
- OCR toggle
- table toggle
- formula toggle
- language selection
- page-range control
- extra export formats: `docx`, `html`, `latex`

### 7. Download And Persist Results Locally

This covers users who want local artifacts instead of just task IDs or result URLs.

It supports:

- downloading lightweight API Markdown to a local file
- downloading the standard API zip package to a local file

## Quick Routing

Choose the interface before doing anything else:

1. Use the lightweight Agent API when the goal is "turn one small document into Markdown fast" and the file is within the lightweight limits.
2. Use the standard parse API when the file is larger, needs better quality, needs table or formula handling at full fidelity, needs batch processing, needs HTML parsing, or the caller needs the output zip package.

## Decision Rules

- Prefer the lightweight Agent API for AI-agent workflows:
  - no token required
  - one file at a time
  - returns a Markdown CDN URL
  - limits: up to 10 MB and 20 pages
- Prefer the standard parse API when any of these are true:
  - file is larger than 10 MB or more than 20 pages
  - user wants `vlm` or `MinerU-HTML`
  - user needs batch mode
  - user needs HTML parsing
  - user needs the full zip output with Markdown, JSON, and optional `docx`/`html`/`latex`
  - user needs stronger handling for complex layout, tables, or formulas

## Required Inputs

- Lightweight Agent API:
  - for remote files: public URL
  - for local files: readable file path
- Standard API:
  - public file URL
  - token in `MINERU_API_TOKEN` or passed explicitly

If a required credential is missing, ask for that concrete item instead of guessing.

## Preferred Workflow

### A. Lightweight Agent API

1. Check file type and size first.
2. For a remote file, call:
   - `python3 scripts/mineru_api.py agent-url --url ... --wait`
3. For a local file, call:
   - `python3 scripts/mineru_api.py agent-file --file ... --wait`
4. If the task finishes with `done`, download the returned Markdown URL when the user needs the actual text locally.
5. If you get `-30001`, `-30002`, or `-30003`, switch to the standard API instead of retrying the lightweight path.

### B. Standard Parse API

1. Confirm a token is available.
2. Submit a task:
   - `python3 scripts/mineru_api.py standard-url --url ... --model-version vlm --wait`
3. Use `pipeline` unless the user clearly wants the better general model; prefer `vlm` for most high-quality parsing tasks.
4. If the source is HTML, set `--model-version MinerU-HTML`.
5. When the task finishes, use the returned `full_zip_url`.

## Guardrails

- Do not send local files to the standard API directly; that API expects a URL, not a raw upload.
- Do not use the lightweight API for HTML files.
- Do not assume `page_range` and `page_ranges` are interchangeable:
  - lightweight API uses `page_range`
  - standard API uses `page_ranges`
- Do not expose or log tokens or pipeline IDs in final user-facing output.
- If a remote source is on GitHub, AWS, or another location that may time out, prefer uploading locally through the lightweight path when possible, or host the file on a stable reachable URL for the standard API.

## Files To Read When Needed

- Read [references/user-facing-capabilities.md](references/user-facing-capabilities.md) for capability design from the user's point of view.
- Read [references/all-capabilities.md](references/all-capabilities.md) for the complete feature list across the parsing APIs.
- Read [references/api-modes.md](references/api-modes.md) for routing and limits.
- Read [references/standard-api.md](references/standard-api.md) for standard API parameters, polling fields, and common errors.

## Bundled Scripts

- [scripts/mineru_api.py](scripts/mineru_api.py): wraps lightweight Agent API and standard parse API.

## Source Pages

- [MinerU API docs](https://mineru.net/apiManage/docs)
