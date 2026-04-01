# Standard Parse API Notes

Source: <https://mineru.net/apiManage/docs>

## Create Task

Endpoint:

```text
POST https://mineru.net/api/v4/extract/task
```

Headers:

```text
Authorization: Bearer <token>
Content-Type: application/json
```

Important request fields:

- `url`: required
- `model_version`: `pipeline`, `vlm`, or `MinerU-HTML`
- `is_ocr`: optional, default `false`
- `enable_formula`: optional, default `true`
- `enable_table`: optional, default `true`
- `language`: optional, default `ch`
- `data_id`: optional business identifier
- `callback`: optional webhook URL
- `seed`: required if using `callback`
- `extra_formats`: optional list of `docx`, `html`, `latex`
- `page_ranges`: optional page selector string
- `no_cache`: optional
- `cache_tolerance`: optional, default `900`

Important differences from the lightweight API:

- standard API uses `page_ranges`
- standard API accepts more file types, larger files, and HTML
- standard API returns `full_zip_url`, not `markdown_url`

## Poll Task

Endpoint:

```text
GET https://mineru.net/api/v4/extract/task/{task_id}
```

State values seen in docs:

- `pending`
- `running`
- `done`
- `failed`
- `converting`

Important response fields:

- `data.task_id`
- `data.data_id`
- `data.state`
- `data.full_zip_url`
- `data.err_msg`

## Common Error Handling

Examples from the docs:

- `A0202`: token error
- `A0211`: token expired
- `-60005`: file too large
- `-60006`: page count exceeds limit
- `-60008`: URL read timeout
- `-60010`: parse failure
- `-60012`: task not found
- `-60015` / `-60016`: file conversion failed
- `-60018`: daily task limit reached
- `-60019`: HTML parse quota exhausted

## Agent Guidance

- Use `vlm` as the default high-quality choice unless the user asks otherwise.
- Use `MinerU-HTML` only for HTML sources.
- If the remote file is on a source likely to time out, warn the user and prefer a more stable URL.
