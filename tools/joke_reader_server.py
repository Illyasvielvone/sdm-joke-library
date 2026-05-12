from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
READER_DIR = ROOT / "reader"
DATA_DIR = ROOT / "data"
MANIFEST_PATH = DATA_DIR / "jokes-manifest.json"
STATE_PATH = DATA_DIR / "reading-state.json"
JOKE_HEADING_RE = re.compile(r"^## (?P<title>.+?) \^(?P<id>[a-z0-9-]+)\s*$")
CALLOUT_RE = re.compile(r"^> \[!(?P<type>[A-Za-z0-9_-]+)\]- (?P<title>.+?)\s*$")
WIKILINK_RE = re.compile(r"\[\[(?P<link>[^\]]+)\]\]")


class ManifestError(RuntimeError):
    """Raised when the vault cannot be converted into a valid manifest."""


class StateError(RuntimeError):
    """Raised when read-state storage cannot be used safely."""


def strip_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw = text[4:end].splitlines()
    meta: dict[str, Any] = {}
    current_key = ""
    for line in raw:
        if not line.strip() or line.lstrip().startswith("- "):
            continue
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            current_key = key.strip()
            value = value.strip().strip('"')
            meta[current_key] = value
    return meta, text[end + 5 :]


def clean_quote_line(line: str) -> str:
    if line.startswith("> "):
        return line[2:]
    if line == ">":
        return ""
    return line


def extract_links(line: str) -> list[str]:
    links: list[str] = []
    for match in WIKILINK_RE.finditer(line):
        target = match.group("link")
        label = target.split("|", 1)[1] if "|" in target else target
        links.append(label.strip())
    return links


def topic_path_for(root: Path, path: Path) -> list[str]:
    rel = path.relative_to(root)
    if rel.parts[0] == "10 Anthology" and len(rel.parts) >= 3:
        return [rel.parts[1], rel.stem]
    if rel.parts[0] == "80 After Dark":
        return ["After Dark", rel.stem]
    return [rel.stem]


def iter_markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for folder in ("10 Anthology", "80 After Dark"):
        base = root / folder
        if base.exists():
            files.extend(sorted(base.rglob("*.md")))
    return files


def parse_note(root: Path, path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    meta, body_text = strip_frontmatter(text)
    lines = body_text.splitlines()
    rel_path = path.relative_to(root).as_posix()
    section = path.relative_to(root).parts[0]
    after_dark = section == "80 After Dark"
    rating = str(meta.get("rating", "after-dark" if after_dark else "mixed"))
    jokes: list[dict[str, Any]] = []
    index = 0

    while index < len(lines):
        heading = JOKE_HEADING_RE.match(lines[index])
        if not heading:
            index += 1
            continue

        joke_id = heading.group("id")
        title = heading.group("title")
        index += 1
        body_lines: list[str] = []
        links: list[str] = []
        callouts: list[dict[str, str]] = []

        while index < len(lines):
            if JOKE_HEADING_RE.match(lines[index]):
                break
            line = lines[index]
            callout_match = CALLOUT_RE.match(line)
            if callout_match:
                callout_type = callout_match.group("type").lower()
                callout_title = callout_match.group("title")
                index += 1
                callout_body: list[str] = []
                while index < len(lines):
                    next_line = lines[index]
                    if JOKE_HEADING_RE.match(next_line) or CALLOUT_RE.match(next_line):
                        break
                    if next_line.startswith(">"):
                        callout_body.append(clean_quote_line(next_line))
                    elif next_line.strip():
                        break
                    index += 1
                callouts.append(
                    {
                        "type": callout_type,
                        "title": callout_title,
                        "body": "\n".join(part for part in callout_body if part).strip(),
                    }
                )
                continue
            if line.startswith("Links:"):
                links = extract_links(line)
            elif line.startswith(">"):
                cleaned = clean_quote_line(line)
                if cleaned:
                    body_lines.append(cleaned)
            index += 1

        jokes.append(
            {
                "id": joke_id,
                "title": title,
                "body": "\n".join(body_lines).strip(),
                "source_path": rel_path,
                "rating": rating,
                "section": section,
                "topic_path": topic_path_for(root, path),
                "links": links,
                "callouts": callouts,
                "after_dark": after_dark,
            }
        )

    return jokes


def build_manifest(root: Path = ROOT) -> dict[str, Any]:
    jokes: list[dict[str, Any]] = []
    seen: dict[str, str] = {}
    for path in iter_markdown_files(root):
        for joke in parse_note(root, path):
            joke_id = joke["id"]
            if joke_id in seen:
                raise ManifestError(f"Duplicate joke id {joke_id!r} in {joke['source_path']} and {seen[joke_id]}")
            seen[joke_id] = joke["source_path"]
            jokes.append(joke)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(jokes),
        "jokes": jokes,
    }
