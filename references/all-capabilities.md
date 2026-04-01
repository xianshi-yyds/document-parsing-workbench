# MinerU Complete Capability List

This file summarizes the parsing capability surface described mainly by the MinerU API docs page.

- API docs: <https://mineru.net/apiManage/docs>

## 1. Standard Parse API Capabilities

Primary purpose:

- high-accuracy document parsing
- complex layout understanding
- structured extraction of document content into packaged outputs

Capabilities:

- submit single parsing task by remote URL
- submit batch parsing task by multiple remote URLs
- process non-HTML documents with `pipeline` or `vlm`
- process HTML documents with `MinerU-HTML`
- handle complex layouts including:
  - tables
  - formulas
  - images
  - charts
  - multi-column layouts
  - scanned or messy documents
- choose OCR on or off
- choose table recognition on or off
- choose formula recognition on or off
- specify language pack
- parse only selected pages with `page_ranges`
- attach a business identifier `data_id`
- receive result by polling
- receive result by callback webhook
- verify callback payload with checksum plus seed
- request additional export formats:
  - `docx`
  - `html`
  - `latex`
- bypass cache with `no_cache`
- control cache age tolerance with `cache_tolerance`
- query task state
- fetch final zip result through `full_zip_url`

Operational characteristics:

- token required
- asynchronous workflow
- URL submission only, no direct raw file upload on this endpoint
- larger limits than the lightweight API

## 2. Lightweight Agent API Capabilities

Primary purpose:

- fast document-to-Markdown conversion for agent workflows

Capabilities:

- submit parsing task for a remote URL
- create a signed upload URL for a local file
- upload a local file with HTTP PUT
- poll task status by `task_id`
- download final Markdown through `markdown_url`
- parse PDF
- parse image files
- parse `docx`
- parse `pptx`
- parse `xls`
- parse `xlsx`
- specify PDF language
- specify simple PDF page range
- enable or disable PDF OCR
- enable or disable PDF table recognition
- enable or disable PDF formula recognition

Operational characteristics:

- no token required
- IP rate limited
- asynchronous workflow
- Markdown output only
- one file at a time
- no HTML support
- lower size and page limits than the standard API

## 3. Practical Mapping For Agents

Use the Standard Parse API when you need:

- best parsing quality
- larger files
- HTML parsing
- batch processing
- zip outputs with JSON and export formats

Use the Lightweight Agent API when you need:

- no credential setup
- one-off parsing
- fast Markdown output for a small file
