# User-Facing Capabilities

This file organizes the skill around what users usually want done, instead of around API names.

## 1. Convert A Document To Markdown

User intent examples:

- "把这个 PDF 转成 Markdown"
- "帮我提取这个文档正文"
- "把这份文档整理成 AI 可读文本"

What the skill can do:

- parse PDF to Markdown
- parse images to Markdown
- parse Word, PPT, Excel class files where supported by MinerU
- parse HTML to Markdown through the standard API
- return Markdown URL or save Markdown locally

Preferred path:

- lightweight API for small files and quick output
- standard API for larger files, HTML, or higher-fidelity parsing

## 2. Convert A Document To Structured Parsing Results

User intent examples:

- "把这个文档解析成结构化结果"
- "我要 JSON 结果，不只是正文"
- "保留版面、表格、公式信息"

What the skill can do:

- return Markdown plus JSON-oriented packaged results
- keep layout-aware parse artifacts
- keep content list and model output files
- return a zip package for local inspection

Preferred path:

- standard API

## 3. Parse A Remote File URL

User intent examples:

- "直接解析这个链接"
- "不要上传本地文件，就处理这个在线 PDF"

What the skill can do:

- submit public file URLs directly
- poll asynchronously until done
- retrieve Markdown or zip results

Preferred path:

- lightweight API for small public files
- standard API for full-result workflows

## 4. Parse A Local File

User intent examples:

- "解析我本地这个 PDF"
- "把桌面上的文件转成 Markdown"

What the skill can do:

- upload a local file via the lightweight API signed-upload flow
- save the final Markdown locally

Important limit:

- standard API is URL-based, not direct local upload

## 5. Parse HTML Pages

User intent examples:

- "把这个网页正文抽出来"
- "解析 HTML 页面"

What the skill can do:

- submit HTML URLs
- use `MinerU-HTML`
- return packaged parsing results

Preferred path:

- standard API only

## 6. Choose Speed Vs Quality

User intent examples:

- "先快速给我一个 Markdown"
- "我要更高质量的解析"
- "表格和公式要尽量保住"

What the skill can do:

- choose lightweight mode for speed
- choose `vlm` for stronger parsing quality
- choose `pipeline` when a simpler standard path is enough
- enable or disable OCR, tables, and formulas

## 7. Download Results As Local Files

User intent examples:

- "把结果下载到本地"
- "给我一个 zip 包"
- "把 Markdown 存成文件"

What the skill can do:

- save Markdown to a local path
- save standard parse zip results to a local path

## Capability Mapping Summary

- Fast Markdown for a small file: lightweight API
- Local file to Markdown: lightweight signed upload
- HTML parsing: standard API with `MinerU-HTML`
- Rich parse artifacts and JSON package: standard API
- Better quality on complex documents: standard API, usually `vlm`
