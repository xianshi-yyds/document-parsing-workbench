#!/usr/bin/env python3
import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests


AGENT_BASE = "https://mineru.net/api/v1/agent"
STANDARD_BASE = "https://mineru.net/api/v4/extract"


def dump(data: Dict[str, Any]) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def request_json(method: str, url: str, **kwargs: Any) -> Dict[str, Any]:
    response = requests.request(method, url, timeout=60, **kwargs)
    response.raise_for_status()
    return response.json()


def poll_agent(task_id: str, interval: int, timeout: int) -> Dict[str, Any]:
    start = time.time()
    while True:
        result = request_json("GET", f"{AGENT_BASE}/parse/{task_id}")
        state = result.get("data", {}).get("state")
        if state in {"done", "failed"}:
            return result
        if timeout >= 0 and time.time() - start > timeout:
            raise TimeoutError(f"Agent parse timed out for task_id={task_id}")
        time.sleep(interval)


def poll_standard(task_id: str, token: str, interval: int, timeout: int) -> Dict[str, Any]:
    start = time.time()
    headers = {"Authorization": f"Bearer {token}"}
    while True:
        result = request_json("GET", f"{STANDARD_BASE}/task/{task_id}", headers=headers)
        state = result.get("data", {}).get("state")
        if state in {"done", "failed"}:
            return result
        if timeout >= 0 and time.time() - start > timeout:
            raise TimeoutError(f"Standard parse timed out for task_id={task_id}")
        time.sleep(interval)


def maybe_download(url: Optional[str], out: Optional[str]) -> None:
    if not url or not out:
        return
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    Path(out).write_bytes(response.content)


def add_agent_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--language", default="ch")
    parser.add_argument("--page-range")
    parser.add_argument("--enable-table", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--is-ocr", action=argparse.BooleanOptionalAction, default=False)
    parser.add_argument("--enable-formula", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--wait", action="store_true")
    parser.add_argument("--interval", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--download-to")


def build_agent_payload(args: argparse.Namespace) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "language": args.language,
        "enable_table": args.enable_table,
        "is_ocr": args.is_ocr,
        "enable_formula": args.enable_formula,
    }
    if args.page_range:
        payload["page_range"] = args.page_range
    return payload


def command_agent_url(args: argparse.Namespace) -> int:
    payload = build_agent_payload(args)
    payload["url"] = args.url
    if args.file_name:
        payload["file_name"] = args.file_name
    created = request_json("POST", f"{AGENT_BASE}/parse/url", json=payload)
    if not args.wait:
        dump(created)
        return 0
    task_id = created["data"]["task_id"]
    result = poll_agent(task_id, args.interval, args.timeout)
    markdown_url = result.get("data", {}).get("markdown_url")
    maybe_download(markdown_url, args.download_to)
    dump(result)
    return 0


def command_agent_file(args: argparse.Namespace) -> int:
    file_path = Path(args.file)
    if not file_path.exists():
        raise FileNotFoundError(file_path)
    payload = build_agent_payload(args)
    payload["file_name"] = args.file_name or file_path.name
    created = request_json("POST", f"{AGENT_BASE}/parse/file", json=payload)
    file_url = created["data"]["file_url"]
    with file_path.open("rb") as fh:
        upload = requests.put(file_url, data=fh, timeout=300)
        upload.raise_for_status()
    if not args.wait:
        dump(created)
        return 0
    task_id = created["data"]["task_id"]
    result = poll_agent(task_id, args.interval, args.timeout)
    markdown_url = result.get("data", {}).get("markdown_url")
    maybe_download(markdown_url, args.download_to)
    dump(result)
    return 0


def command_agent_status(args: argparse.Namespace) -> int:
    result = request_json("GET", f"{AGENT_BASE}/parse/{args.task_id}")
    markdown_url = result.get("data", {}).get("markdown_url")
    maybe_download(markdown_url, args.download_to)
    dump(result)
    return 0


def command_standard_url(args: argparse.Namespace) -> int:
    token = args.token or os.getenv("MINERU_API_TOKEN")
    if not token:
        raise ValueError("Missing token. Pass --token or set MINERU_API_TOKEN.")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "url": args.url,
        "model_version": args.model_version,
    }
    if args.language:
        payload["language"] = args.language
    if args.page_ranges:
        payload["page_ranges"] = args.page_ranges
    if args.data_id:
        payload["data_id"] = args.data_id
    if args.callback:
        payload["callback"] = args.callback
    if args.seed:
        payload["seed"] = args.seed
    if args.extra_formats:
        payload["extra_formats"] = [item.strip() for item in args.extra_formats.split(",") if item.strip()]
    payload["is_ocr"] = args.is_ocr
    payload["enable_formula"] = args.enable_formula
    payload["enable_table"] = args.enable_table
    payload["no_cache"] = args.no_cache
    if args.cache_tolerance is not None:
        payload["cache_tolerance"] = args.cache_tolerance
    created = request_json("POST", f"{STANDARD_BASE}/task", headers=headers, json=payload)
    if not args.wait:
        dump(created)
        return 0
    task_id = created["data"]["task_id"]
    result = poll_standard(task_id, token, args.interval, args.timeout)
    zip_url = result.get("data", {}).get("full_zip_url")
    maybe_download(zip_url, args.download_to)
    dump(result)
    return 0


def command_standard_status(args: argparse.Namespace) -> int:
    token = args.token or os.getenv("MINERU_API_TOKEN")
    if not token:
        raise ValueError("Missing token. Pass --token or set MINERU_API_TOKEN.")
    headers = {"Authorization": f"Bearer {token}"}
    result = request_json("GET", f"{STANDARD_BASE}/task/{args.task_id}", headers=headers)
    zip_url = result.get("data", {}).get("full_zip_url")
    maybe_download(zip_url, args.download_to)
    dump(result)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MinerU API helper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    agent_url = subparsers.add_parser("agent-url", help="Parse a remote file with the lightweight Agent API")
    agent_url.add_argument("--url", required=True)
    agent_url.add_argument("--file-name")
    add_agent_args(agent_url)
    agent_url.set_defaults(func=command_agent_url)

    agent_file = subparsers.add_parser("agent-file", help="Upload a local file to the lightweight Agent API")
    agent_file.add_argument("--file", required=True)
    agent_file.add_argument("--file-name")
    add_agent_args(agent_file)
    agent_file.set_defaults(func=command_agent_file)

    agent_status = subparsers.add_parser("agent-status", help="Check lightweight Agent API task status")
    agent_status.add_argument("--task-id", required=True)
    agent_status.add_argument("--download-to")
    agent_status.set_defaults(func=command_agent_status)

    standard_url = subparsers.add_parser("standard-url", help="Submit a remote file to the standard parse API")
    standard_url.add_argument("--url", required=True)
    standard_url.add_argument("--token")
    standard_url.add_argument("--model-version", default="vlm", choices=["pipeline", "vlm", "MinerU-HTML"])
    standard_url.add_argument("--language", default="ch")
    standard_url.add_argument("--page-ranges")
    standard_url.add_argument("--data-id")
    standard_url.add_argument("--callback")
    standard_url.add_argument("--seed")
    standard_url.add_argument("--extra-formats")
    standard_url.add_argument("--is-ocr", action=argparse.BooleanOptionalAction, default=False)
    standard_url.add_argument("--enable-formula", action=argparse.BooleanOptionalAction, default=True)
    standard_url.add_argument("--enable-table", action=argparse.BooleanOptionalAction, default=True)
    standard_url.add_argument("--no-cache", action=argparse.BooleanOptionalAction, default=False)
    standard_url.add_argument("--cache-tolerance", type=int)
    standard_url.add_argument("--wait", action="store_true")
    standard_url.add_argument("--interval", type=int, default=5)
    standard_url.add_argument("--timeout", type=int, default=600)
    standard_url.add_argument("--download-to")
    standard_url.set_defaults(func=command_standard_url)

    standard_status = subparsers.add_parser("standard-status", help="Check standard parse API task status")
    standard_status.add_argument("--task-id", required=True)
    standard_status.add_argument("--token")
    standard_status.add_argument("--download-to")
    standard_status.set_defaults(func=command_standard_status)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
