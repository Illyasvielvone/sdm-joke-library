# Joke Reader Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local file-backed joke reader website for the Obsidian humour anthology.

**Architecture:** A Python standard-library local server parses vault Markdown, regenerates `data/jokes-manifest.json` on launch, owns `data/reading-state.json`, exposes JSON APIs, and serves a vanilla HTML/CSS/JavaScript frontend from `reader/`. Anthology Markdown remains read-only; read status is persisted only in app-owned data files.

**Tech Stack:** Python 3 standard library, `unittest`, `http.server`, JSON files, vanilla HTML/CSS/JavaScript, SVG/CSS animation.

---

## File Structure

Create or modify these files:

- Create: `tools/joke_reader_server.py`
  - Owns Markdown parsing, launch-time manifest regeneration, state-file operations, API handlers, and static-file serving.
- Create: `tests/test_joke_reader_server.py`
  - Tests parser, duplicate-ID detection, after-dark detection, state initialization, state updates, malformed-state protection, and API behavior.
- Create: `reader/index.html`
  - App shell and semantic controls.
- Create: `reader/styles.css`
  - Blue Topaz-inspired layout, focused/filter modes, soft morphing wave wallpaper, side meteor effects, reduced-motion support.
- Create: `reader/app.js`
  - Fetches manifest/state, manages queue/history/filter state, handles keyboard and mouse controls, auto-read dwell timer, explanation stepping, manual manifest regeneration, and help overlay.
- Create: `data/.gitkeep`
  - Keeps the app-owned data directory in git while allowing generated JSON to be ignored if desired.
- Modify: `.gitignore`
  - Ignore generated reader state and manifest files: `data/jokes-manifest.json`, `data/reading-state.json`, `data/reading-state.json.tmp`.

## Task 1: Parser And Manifest Model

**Files:**
- Create: `tests/test_joke_reader_server.py`
- Create: `tools/joke_reader_server.py`

- [x] **Step 1: Write parser tests**

Create `tests/test_joke_reader_server.py` with these initial tests:

```python
import json
import tempfile
import unittest
from pathlib import Path

from tools import joke_reader_server as reader


SAMPLE_NOTE = """---
title: "Programming and Debugging"
rating: mixed
tags:
  - jokes/04-engineering-and-cs
related:
  - "[[Debugging]]"
---

# Programming and Debugging

## Jokes

## Temporary Variable With Confidence ^programming-and-debugging-temporary-variable-with-confidence-002

> I labelled the temporary variable `temporary`.
> It is now older than two project managers.

Links: [[10 Anthology/04 Engineering & CS/Programming and Debugging|Programming and Debugging]] · [[Deadpan]] · [[Understatement]] · [[Engineering Communication]]

> [!note]- Why it works
> The line stays emotionally flat while the situation is clearly unreasonable.

> [!tip]- English to notice
> The phrase sounds calm on the surface, which lets the irritation sit underneath.

## A Small Problem ^programming-and-debugging-a-small-problem-003

> The race condition did not fail.
> It produced a very specific educational waveform.

Links: [[Debugging]] · [[The Unsaid Part]]

> [!note]- Why it works
> The joke leaves the harshest thought implied.
"""


class ParserTests(unittest.TestCase):
    def make_vault(self):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        note_path = root / "10 Anthology" / "04 Engineering & CS" / "Programming and Debugging.md"
        note_path.parent.mkdir(parents=True)
        note_path.write_text(SAMPLE_NOTE, encoding="utf-8")
        after_dark = root / "80 After Dark" / "Dark Humour.md"
        after_dark.parent.mkdir(parents=True)
        after_dark.write_text(
            "---\ntitle: Dark Humour\nrating: after-dark\n---\n\n"
            "## The Honest Thought ^dark-humour-the-honest-thought-001\n\n"
            "> I made a five-year plan.\n> My anxiety filed a minority report.\n\n"
            "Links: [[Dark Humour]]\n\n"
            "> [!note]- Why it works\n> It treats anxiety like bureaucracy.\n",
            encoding="utf-8",
        )
        return temp, root

    def test_parse_manifest_extracts_jokes_and_callouts(self):
        temp, root = self.make_vault()
        with temp:
            manifest = reader.build_manifest(root)

        first = manifest["jokes"][0]
        self.assertEqual(first["id"], "programming-and-debugging-temporary-variable-with-confidence-002")
        self.assertEqual(first["title"], "Temporary Variable With Confidence")
        self.assertEqual(
            first["body"],
            "I labelled the temporary variable `temporary`.\nIt is now older than two project managers.",
        )
        self.assertEqual(first["rating"], "mixed")
        self.assertEqual(first["section"], "10 Anthology")
        self.assertEqual(first["topic_path"], ["04 Engineering & CS", "Programming and Debugging"])
        self.assertIn("Understatement", first["links"])
        self.assertEqual([callout["title"] for callout in first["callouts"]], ["Why it works", "English to notice"])

    def test_after_dark_items_are_flagged(self):
        temp, root = self.make_vault()
        with temp:
            manifest = reader.build_manifest(root)

        after_dark = [item for item in manifest["jokes"] if item["after_dark"]]
        self.assertEqual(len(after_dark), 1)
        self.assertEqual(after_dark[0]["rating"], "after-dark")
        self.assertEqual(after_dark[0]["section"], "80 After Dark")

    def test_duplicate_block_ids_raise_error(self):
        temp, root = self.make_vault()
        with temp:
            duplicate = root / "10 Anthology" / "04 Engineering & CS" / "Duplicate.md"
            duplicate.write_text(
                "## Copy ^programming-and-debugging-a-small-problem-003\n\n"
                "> Same ID.\n\nLinks: [[Debugging]]\n",
                encoding="utf-8",
            )
            with self.assertRaises(reader.ManifestError):
                reader.build_manifest(root)
```

- [x] **Step 2: Run parser tests and verify failure**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
```

Expected: FAIL with `ModuleNotFoundError` or missing parser symbols because `tools/joke_reader_server.py` does not exist yet.

- [x] **Step 3: Implement parser and manifest generation**

Create `tools/joke_reader_server.py` with parser support:

```python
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
```

- [x] **Step 4: Run parser tests and verify pass**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
```

Expected: PASS for the three parser tests.

- [x] **Step 5: Commit parser work**

Run:

```bash
git add tools/joke_reader_server.py tests/test_joke_reader_server.py
git commit -m "feat: add joke manifest parser"
```

## Task 2: File-Backed Read State

**Files:**
- Modify: `tests/test_joke_reader_server.py`
- Modify: `tools/joke_reader_server.py`
- Create: `data/.gitkeep`
- Modify: `.gitignore`

- [x] **Step 1: Add state tests**

Append these tests to `tests/test_joke_reader_server.py`:

```python
class StateTests(unittest.TestCase):
    def test_missing_state_initializes_empty_file(self):
        with tempfile.TemporaryDirectory() as temp:
            state_path = Path(temp) / "data" / "reading-state.json"
            state = reader.load_state(state_path)
            self.assertEqual(state, {})
            self.assertEqual(json.loads(state_path.read_text(encoding="utf-8")), {})

    def test_mark_read_and_unread_updates_only_target_id(self):
        with tempfile.TemporaryDirectory() as temp:
            state_path = Path(temp) / "reading-state.json"
            reader.write_state(state_path, {"existing": {"read": True, "read_at": "2026-05-12T00:00:00+00:00"}})
            state = reader.set_read_state(state_path, "target", True)
            self.assertTrue(state["target"]["read"])
            self.assertIn("read_at", state["target"])
            self.assertTrue(state["existing"]["read"])

            state = reader.set_read_state(state_path, "target", False)
            self.assertFalse(state["target"]["read"])
            self.assertIsNone(state["target"]["read_at"])
            self.assertTrue(state["existing"]["read"])

    def test_malformed_state_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            state_path = Path(temp) / "reading-state.json"
            state_path.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(reader.StateError):
                reader.load_state(state_path)
            self.assertEqual(state_path.read_text(encoding="utf-8"), "{not valid json")
```

- [x] **Step 2: Run state tests and verify failure**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
```

Expected: FAIL with missing `load_state`, `write_state`, or `set_read_state`.

- [x] **Step 3: Implement state helpers**

Append these functions to `tools/joke_reader_server.py`:

```python
def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def load_json_file(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise StateError(f"Malformed JSON in {path}") from exc


def write_json_atomic(path: Path, payload: Any) -> None:
    ensure_parent(path)
    temp_path = path.with_name(f"{path.name}.tmp")
    with temp_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    temp_path.replace(path)


def load_state(path: Path = STATE_PATH) -> dict[str, Any]:
    ensure_parent(path)
    if not path.exists():
        write_json_atomic(path, {})
        return {}
    state = load_json_file(path)
    if not isinstance(state, dict):
        raise StateError(f"State file {path} must contain a JSON object")
    return state


def write_state(path: Path, state: dict[str, Any]) -> None:
    write_json_atomic(path, state)


def set_read_state(path: Path, joke_id: str, read: bool) -> dict[str, Any]:
    state = load_state(path)
    state[joke_id] = {
        "read": read,
        "read_at": datetime.now(timezone.utc).isoformat() if read else None,
    }
    write_state(path, state)
    return state


def save_manifest(root: Path = ROOT, path: Path = MANIFEST_PATH) -> dict[str, Any]:
    manifest = build_manifest(root)
    write_json_atomic(path, manifest)
    return manifest


def load_manifest(root: Path = ROOT, path: Path = MANIFEST_PATH) -> dict[str, Any]:
    if not path.exists():
        return save_manifest(root, path)
    try:
        manifest = load_json_file(path)
    except StateError:
        return save_manifest(root, path)
    if not isinstance(manifest, dict) or "jokes" not in manifest:
        return save_manifest(root, path)
    return manifest
```

- [x] **Step 4: Track data directory and ignore generated JSON**

Create `data/.gitkeep` as an empty file.

Add these lines to `.gitignore`:

```gitignore
# Joke reader generated data
data/jokes-manifest.json
data/reading-state.json
data/reading-state.json.tmp
```

- [x] **Step 5: Run tests and verify pass**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
```

Expected: PASS for parser and state tests.

- [x] **Step 6: Commit state work**

Run:

```bash
git add .gitignore data/.gitkeep tools/joke_reader_server.py tests/test_joke_reader_server.py
git commit -m "feat: add file-backed reading state"
```

## Task 3: Local HTTP API And Static Server

**Files:**
- Modify: `tests/test_joke_reader_server.py`
- Modify: `tools/joke_reader_server.py`

- [x] **Step 1: Add API unit tests**

Append these tests to `tests/test_joke_reader_server.py`:

```python
class ApiHelperTests(unittest.TestCase):
    def test_api_response_shapes(self):
        response = reader.json_response({"ok": True}, HTTPStatus.CREATED)
        self.assertEqual(response["status"], 201)
        self.assertEqual(response["body"], b'{\n  "ok": true\n}\n')
        self.assertEqual(response["headers"]["Content-Type"], "application/json; charset=utf-8")

    def test_state_payload_validation(self):
        self.assertEqual(reader.validate_state_payload({"id": "abc", "read": True}), ("abc", True))
        with self.assertRaises(reader.StateError):
            reader.validate_state_payload({"id": "", "read": True})
        with self.assertRaises(reader.StateError):
            reader.validate_state_payload({"id": "abc", "read": "yes"})
```

- [x] **Step 2: Run API tests and verify failure**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
```

Expected: FAIL with missing API helper functions.

- [x] **Step 3: Implement API helpers and request handler**

Append these API helpers and handler to `tools/joke_reader_server.py`:

```python
def json_response(payload: Any, status: HTTPStatus = HTTPStatus.OK) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    return {
        "status": int(status),
        "headers": {"Content-Type": "application/json; charset=utf-8"},
        "body": body,
    }


def validate_state_payload(payload: Any) -> tuple[str, bool]:
    if not isinstance(payload, dict):
        raise StateError("Request payload must be a JSON object")
    joke_id = payload.get("id")
    read = payload.get("read")
    if not isinstance(joke_id, str) or not joke_id:
        raise StateError("Request payload must include a non-empty string id")
    if not isinstance(read, bool):
        raise StateError("Request payload must include a boolean read value")
    return joke_id, read


class JokeReaderHandler(SimpleHTTPRequestHandler):
    server_version = "JokeReader/0.1"

    def __init__(self, *args: Any, directory: str | None = None, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(READER_DIR), **kwargs)

    def send_json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        response = json_response(payload, status)
        self.send_response(response["status"])
        for key, value in response["headers"].items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(response["body"])))
        self.end_headers()
        self.wfile.write(response["body"])

    def send_error_json(self, message: str, status: HTTPStatus = HTTPStatus.BAD_REQUEST) -> None:
        self.send_json({"error": message}, status)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/api/manifest":
                self.send_json(load_manifest())
                return
            if path == "/api/state":
                self.send_json(load_state())
                return
            if path == "/api/health":
                self.send_json({"ok": True})
                return
        except (ManifestError, StateError) as exc:
            self.send_error_json(str(exc), HTTPStatus.INTERNAL_SERVER_ERROR)
            return
        super().do_GET()

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/api/manifest/regenerate":
                self.send_json(save_manifest())
                return
            if path == "/api/state":
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                joke_id, read = validate_state_payload(payload)
                self.send_json(set_read_state(STATE_PATH, joke_id, read))
                return
            self.send_error_json("Unknown API endpoint", HTTPStatus.NOT_FOUND)
        except json.JSONDecodeError:
            self.send_error_json("Request body must be valid JSON")
        except (ManifestError, StateError) as exc:
            self.send_error_json(str(exc), HTTPStatus.BAD_REQUEST)


def run_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    READER_DIR.mkdir(exist_ok=True)
    save_manifest()
    load_state()
    server = ThreadingHTTPServer((host, port), JokeReaderHandler)
    url = f"http://{host}:{port}/"
    print(f"Joke reader running at {url}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping joke reader.", flush=True)
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the local joke reader server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8765, type=int)
    parser.add_argument("--regenerate-manifest", action="store_true")
    args = parser.parse_args(argv)
    if args.regenerate_manifest:
        manifest = save_manifest()
        print(f"Generated {manifest['count']} jokes at {MANIFEST_PATH}")
        return 0
    run_server(args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [x] **Step 4: Run tests and generate manifest**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
python3 tools/joke_reader_server.py --regenerate-manifest
```

Expected: tests PASS; manifest command prints `Generated 2301 jokes at .../data/jokes-manifest.json`.

- [x] **Step 5: Commit API work**

Run:

```bash
git add tools/joke_reader_server.py tests/test_joke_reader_server.py
git commit -m "feat: serve joke reader API"
```

## Task 4: Reader App Shell And Rendering

**Files:**
- Create: `reader/index.html`
- Create: `reader/styles.css`
- Create: `reader/app.js`

- [x] **Step 1: Create HTML shell**

Create `reader/index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Joke Reader</title>
    <link rel="stylesheet" href="/styles.css">
  </head>
  <body>
    <div class="wallpaper" aria-hidden="true">
      <div class="meteor-lane meteor-lane-left"></div>
      <div class="meteor-lane meteor-lane-right"></div>
      <svg class="waves" viewBox="0 0 1440 260" preserveAspectRatio="none">
        <path class="wave wave-a" d="M0,92 C120,116 218,66 350,88 C478,110 546,158 704,126 C842,98 919,62 1060,92 C1195,121 1286,151 1440,112 L1440,260 L0,260 Z"></path>
        <path class="wave wave-b" d="M0,142 C140,116 221,155 354,138 C502,119 574,105 724,132 C872,159 948,178 1084,144 C1228,109 1328,128 1440,150 L1440,260 L0,260 Z"></path>
        <path class="wave wave-c" d="M0,184 C124,166 240,195 366,178 C502,160 596,176 724,188 C848,200 956,164 1090,178 C1222,191 1324,210 1440,184 L1440,260 L0,260 Z"></path>
      </svg>
    </div>

    <main id="app" class="app mode-read">
      <header class="topbar">
        <button id="modeToggle" class="segmented" type="button" aria-label="Switch mode">
          <span class="is-active">Read</span>
          <span>Filters</span>
        </button>
        <div class="read-actions" aria-label="Reader controls">
          <button id="prevButton" type="button" title="Previous joke (Left)">←</button>
          <button id="nextButton" type="button" title="Next joke (Right)">→</button>
          <button id="readButton" type="button" title="Mark read (Down)">✓</button>
          <button id="unreadButton" type="button" title="Mark unread (Up)">↥</button>
        </div>
        <button id="helpButton" class="help-button" type="button" title="Help (?)">?</button>
      </header>

      <section class="reader-card" aria-live="polite">
        <h1 id="jokeTitle">Loading jokes...</h1>
        <blockquote id="jokeBody"></blockquote>
        <div id="callouts" class="callouts"></div>
        <div id="statusLine" class="status-line"></div>
        <div class="card-actions">
          <button id="allCalloutsButton" type="button">Expand all</button>
          <button id="shuffleButton" type="button">Reshuffle</button>
        </div>
      </section>

      <aside class="filter-desk" aria-label="Filter desk">
        <section>
          <h2>Topics</h2>
          <div id="topicFilters" class="topic-filters"></div>
        </section>
        <section>
          <h2>Read State</h2>
          <label><input type="radio" name="readFilter" value="unread" checked> Unread</label>
          <label><input type="radio" name="readFilter" value="all"> All</label>
          <label><input type="radio" name="readFilter" value="read"> Read</label>
        </section>
        <section>
          <h2>After Dark</h2>
          <label><input id="afterDarkOnly" type="checkbox"> Separate after-dark mode</label>
          <label><input id="mixAfterDark" type="checkbox"> Mix after-dark into queue</label>
        </section>
        <section>
          <h2>Queue</h2>
          <p id="queueStats">No queue yet.</p>
          <button id="regenerateButton" type="button">Regenerate manifest</button>
        </section>
      </aside>

      <dialog id="helpDialog">
        <h2>Keyboard Help</h2>
        <dl>
          <dt>Right / Left</dt><dd>Next / previous joke</dd>
          <dt>Down / Up</dt><dd>Mark read / unread</dd>
          <dt>Space or Enter</dt><dd>Step through explanations</dd>
          <dt>A</dt><dd>Expand or collapse all explanations</dd>
          <dt>F</dt><dd>Switch Read and Filters</dd>
          <dt>R</dt><dd>Reshuffle current queue</dd>
          <dt>/</dt><dd>Open this help overlay</dd>
        </dl>
        <button id="closeHelpButton" type="button">Close</button>
      </dialog>
    </main>

    <script src="/app.js" defer></script>
  </body>
</html>
```

- [x] **Step 2: Create initial app JavaScript**

Create `reader/app.js` with loading and rendering:

```javascript
const state = {
  manifest: [],
  readState: {},
  current: null,
  queue: [],
  history: [],
  filters: {
    readState: "unread",
    topics: new Set(),
    afterDarkOnly: false,
    mixAfterDark: false
  },
  expandedCallouts: new Set(),
  autoReadTimer: null
};

const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: {"Content-Type": "application/json"},
    ...options
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || `Request failed: ${response.status}`);
  }
  return payload;
}

function isRead(joke) {
  return Boolean(state.readState[joke.id]?.read);
}

function topicKey(joke) {
  return joke.topic_path.join(" / ");
}

function buildTopicFilters() {
  const topics = [...new Set(state.manifest.map(topicKey))].sort();
  const container = $("topicFilters");
  container.innerHTML = "";
  for (const topic of topics) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.value = topic;
    input.addEventListener("change", () => {
      if (input.checked) state.filters.topics.add(topic);
      else state.filters.topics.delete(topic);
      rebuildQueue();
      showNext();
    });
    label.append(input, ` ${topic}`);
    container.append(label);
  }
}

function matchesFilters(joke) {
  if (state.filters.afterDarkOnly && !joke.after_dark) return false;
  if (!state.filters.mixAfterDark && !state.filters.afterDarkOnly && joke.after_dark) return false;
  if (state.filters.topics.size && !state.filters.topics.has(topicKey(joke))) return false;
  if (state.filters.readState === "unread" && isRead(joke)) return false;
  if (state.filters.readState === "read" && !isRead(joke)) return false;
  return true;
}

function shuffle(items) {
  const copy = [...items];
  for (let index = copy.length - 1; index > 0; index -= 1) {
    const other = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[other]] = [copy[other], copy[index]];
  }
  return copy;
}

function rebuildQueue() {
  state.queue = shuffle(state.manifest.filter(matchesFilters));
  $("queueStats").textContent = `${state.queue.length} matching jokes`;
}

function renderCallouts(joke) {
  const container = $("callouts");
  container.innerHTML = "";
  joke.callouts.forEach((callout, index) => {
    const item = document.createElement("details");
    item.className = "callout";
    item.open = state.expandedCallouts.has(index);
    item.addEventListener("toggle", () => {
      if (item.open) state.expandedCallouts.add(index);
      else state.expandedCallouts.delete(index);
      updateAllCalloutsButton();
    });
    const summary = document.createElement("summary");
    summary.textContent = callout.title;
    const body = document.createElement("p");
    body.textContent = callout.body;
    item.append(summary, body);
    container.append(item);
  });
  updateAllCalloutsButton();
}

function updateAllCalloutsButton() {
  if (!state.current) return;
  const allOpen = state.current.callouts.length > 0 && state.expandedCallouts.size === state.current.callouts.length;
  $("allCalloutsButton").textContent = allOpen ? "Collapse all" : "Expand all";
}

function renderCurrent() {
  if (!state.current) {
    $("jokeTitle").textContent = "No jokes match these filters";
    $("jokeBody").textContent = "Open Filters and loosen the selected range.";
    $("callouts").innerHTML = "";
    $("statusLine").textContent = "";
    return;
  }
  $("jokeTitle").textContent = state.current.title;
  $("jokeBody").textContent = state.current.body;
  $("statusLine").textContent = isRead(state.current) ? "Read" : "Unread";
  renderCallouts(state.current);
  scheduleAutoRead();
}

function showNext() {
  if (state.current) state.history.push(state.current);
  state.current = state.queue.shift() || null;
  state.expandedCallouts.clear();
  renderCurrent();
  $("queueStats").textContent = `${state.queue.length} queued after current`;
}

function showPrevious() {
  const previous = state.history.pop();
  if (!previous) return;
  if (state.current) state.queue.unshift(state.current);
  state.current = previous;
  state.expandedCallouts.clear();
  renderCurrent();
}

async function setRead(read) {
  if (!state.current) return;
  state.readState = await api("/api/state", {
    method: "POST",
    body: JSON.stringify({id: state.current.id, read})
  });
  $("statusLine").textContent = read ? "Read" : "Unread";
}

function scheduleAutoRead() {
  clearTimeout(state.autoReadTimer);
  if (!state.current || isRead(state.current)) return;
  state.autoReadTimer = setTimeout(() => setRead(true), 2500);
}

async function init() {
  const manifest = await api("/api/manifest");
  state.manifest = manifest.jokes;
  state.readState = await api("/api/state");
  buildTopicFilters();
  rebuildQueue();
  showNext();
}

document.addEventListener("DOMContentLoaded", () => {
  init().catch((error) => {
    $("jokeTitle").textContent = "Reader failed to load";
    $("jokeBody").textContent = error.message;
  });
});
```

- [x] **Step 3: Create initial CSS**

Create `reader/styles.css` with base layout:

```css
:root {
  --ink: #1d2935;
  --muted: #637283;
  --line: #dbe5ec;
  --leaf: #cae9bc;
  --leaf-deep: #26724d;
  --brown: #8a4b35;
  --card: rgba(255, 255, 255, 0.84);
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  min-height: 100vh;
  color: var(--ink);
  font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: linear-gradient(180deg, #fbfdff 0%, #eef5fb 100%);
}

button,
input {
  font: inherit;
}

button {
  border: 1px solid #d6e1e8;
  border-radius: 7px;
  background: rgba(255, 255, 255, 0.84);
  color: var(--brown);
  min-height: 34px;
  padding: 6px 10px;
  cursor: pointer;
}

.app {
  min-height: 100vh;
  position: relative;
  z-index: 2;
  padding: 68px 32px 40px;
}

.topbar {
  position: fixed;
  z-index: 5;
  top: 0;
  left: 0;
  right: 0;
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0 20px;
  border-bottom: 1px solid rgba(219, 229, 236, 0.8);
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(12px);
}

.segmented {
  display: inline-grid;
  grid-template-columns: 1fr 1fr;
  padding: 0;
  overflow: hidden;
}

.segmented span {
  padding: 6px 12px;
}

.segmented .is-active {
  background: var(--leaf);
  color: #0d4d31;
  font-weight: 700;
}

.read-actions {
  display: flex;
  gap: 8px;
}

.help-button {
  opacity: 0;
  transform: translateY(-4px);
  pointer-events: none;
  transition: opacity 180ms ease, transform 180ms ease;
}

.mode-filter .help-button {
  opacity: 1;
  transform: translateY(0);
  pointer-events: auto;
}

.reader-card {
  width: min(860px, calc(100vw - 96px));
  min-height: 430px;
  margin: 36px auto 0;
  border: 1px solid #dce8ef;
  border-radius: 8px;
  background: var(--card);
  box-shadow: 0 20px 64px rgba(35, 58, 78, 0.15);
  backdrop-filter: blur(14px);
  padding: 32px 42px 28px;
}

.reader-card h1 {
  margin: 0 0 38px;
  font-size: clamp(1.5rem, 2.8vw, 2.2rem);
}

.reader-card blockquote {
  margin: 0 0 44px;
  border-left: 4px solid #7fbffe;
  padding-left: 18px;
  white-space: pre-line;
  font-size: clamp(1.3rem, 2.5vw, 2rem);
  line-height: 1.58;
}

.callouts {
  display: grid;
  gap: 9px;
}

.callout {
  border: 1px solid #d9e6ee;
  border-radius: 7px;
  background: #eef6fb;
  color: #425c73;
  padding: 9px 12px;
}

.callout summary {
  cursor: pointer;
  font-weight: 700;
}

.callout p {
  margin: 10px 0 0;
  white-space: pre-line;
}

.status-line {
  margin-top: 18px;
  color: var(--muted);
}

.card-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 18px;
}

.filter-desk {
  position: fixed;
  top: 52px;
  right: 0;
  bottom: 0;
  width: min(390px, 94vw);
  overflow: auto;
  padding: 18px;
  border-left: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.84);
  backdrop-filter: blur(14px);
  transform: translateX(100%);
  transition: transform 220ms ease;
}

.mode-filter .filter-desk {
  transform: translateX(0);
}

.filter-desk section {
  margin-bottom: 18px;
}

.filter-desk h2 {
  margin: 0 0 8px;
  font-size: 1rem;
}

.topic-filters {
  display: grid;
  gap: 7px;
}

dialog {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 22px;
}

dialog::backdrop {
  background: rgba(25, 38, 52, 0.24);
}
```

- [x] **Step 4: Smoke-test static app through local server**

Run:

```bash
python3 tools/joke_reader_server.py --port 8765
```

Open `http://127.0.0.1:8765/`.

Expected: one joke renders in the focused card, the server regenerates `data/jokes-manifest.json` on launch, the API creates `data/reading-state.json`, and no tag chips appear inside the card.

- [x] **Step 5: Commit app shell**

Run:

```bash
git add reader/index.html reader/styles.css reader/app.js
git commit -m "feat: add joke reader app shell"
```

## Task 5: Controls, Filters, And Callout Stepping

**Files:**
- Modify: `reader/app.js`
- Modify: `reader/styles.css`

- [x] **Step 1: Implement mode switch, keyboard controls, and callout stepping**

Replace the event setup section at the bottom of `reader/app.js` with:

```javascript
function setMode(mode) {
  const app = $("app");
  app.classList.toggle("mode-read", mode === "read");
  app.classList.toggle("mode-filter", mode === "filter");
  const labels = $("modeToggle").querySelectorAll("span");
  labels[0].classList.toggle("is-active", mode === "read");
  labels[1].classList.toggle("is-active", mode === "filter");
}

function toggleMode() {
  const isFilter = $("app").classList.contains("mode-filter");
  setMode(isFilter ? "read" : "filter");
}

function stepCallouts() {
  if (!state.current || state.current.callouts.length === 0) return;
  const total = state.current.callouts.length;
  if (state.expandedCallouts.size < total) {
    for (let index = 0; index < total; index += 1) {
      if (!state.expandedCallouts.has(index)) {
        state.expandedCallouts.add(index);
        break;
      }
    }
  } else {
    for (let index = total - 1; index >= 0; index -= 1) {
      if (state.expandedCallouts.has(index)) {
        state.expandedCallouts.delete(index);
        break;
      }
    }
  }
  renderCallouts(state.current);
}

function toggleAllCallouts() {
  if (!state.current) return;
  const total = state.current.callouts.length;
  if (state.expandedCallouts.size === total) {
    state.expandedCallouts.clear();
  } else {
    state.expandedCallouts = new Set(state.current.callouts.map((_, index) => index));
  }
  renderCallouts(state.current);
}

function openHelp() {
  const dialog = $("helpDialog");
  if (typeof dialog.showModal === "function") dialog.showModal();
}

function closeHelp() {
  $("helpDialog").close();
}

function handleKeydown(event) {
  const tag = event.target.tagName;
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
  if (event.key === "ArrowRight") {
    event.preventDefault();
    showNext();
  } else if (event.key === "ArrowLeft") {
    event.preventDefault();
    showPrevious();
  } else if (event.key === "ArrowDown") {
    event.preventDefault();
    setRead(true);
  } else if (event.key === "ArrowUp") {
    event.preventDefault();
    setRead(false);
  } else if (event.key === " " || event.key === "Enter") {
    event.preventDefault();
    stepCallouts();
  } else if (event.key.toLowerCase() === "a") {
    event.preventDefault();
    toggleAllCallouts();
  } else if (event.key.toLowerCase() === "f") {
    event.preventDefault();
    toggleMode();
  } else if (event.key.toLowerCase() === "r") {
    event.preventDefault();
    rebuildQueue();
    showNext();
  } else if (event.key === "/") {
    event.preventDefault();
    openHelp();
  }
}

function bindControls() {
  $("modeToggle").addEventListener("click", toggleMode);
  $("prevButton").addEventListener("click", showPrevious);
  $("nextButton").addEventListener("click", showNext);
  $("readButton").addEventListener("click", () => setRead(true));
  $("unreadButton").addEventListener("click", () => setRead(false));
  $("shuffleButton").addEventListener("click", () => {
    rebuildQueue();
    showNext();
  });
  $("regenerateButton").addEventListener("click", async () => {
    const manifest = await api("/api/manifest/regenerate", {method: "POST"});
    state.manifest = manifest.jokes;
    buildTopicFilters();
    rebuildQueue();
    showNext();
  });
  $("allCalloutsButton").addEventListener("click", toggleAllCallouts);
  $("helpButton").addEventListener("click", openHelp);
  $("closeHelpButton").addEventListener("click", closeHelp);
  document.addEventListener("keydown", handleKeydown);
  document.querySelectorAll("input[name='readFilter']").forEach((input) => {
    input.addEventListener("change", () => {
      state.filters.readState = input.value;
      rebuildQueue();
      showNext();
    });
  });
  $("afterDarkOnly").addEventListener("change", (event) => {
    state.filters.afterDarkOnly = event.target.checked;
    rebuildQueue();
    showNext();
  });
  $("mixAfterDark").addEventListener("change", (event) => {
    state.filters.mixAfterDark = event.target.checked;
    rebuildQueue();
    showNext();
  });
}

document.addEventListener("DOMContentLoaded", () => {
  bindControls();
  init().catch((error) => {
    $("jokeTitle").textContent = "Reader failed to load";
    $("jokeBody").textContent = error.message;
  });
});
```

- [x] **Step 2: Add after-dark visual state**

Add this function to `reader/app.js` and call it at the end of `rebuildQueue()`:

```javascript
function updateAfterDarkMode() {
  $("app").classList.toggle("after-dark-active", state.filters.afterDarkOnly || state.filters.mixAfterDark);
}
```

Add this CSS to `reader/styles.css`:

```css
.after-dark-active .topbar {
  border-bottom-color: rgba(138, 75, 53, 0.38);
}

.after-dark-active .reader-card {
  box-shadow: 0 20px 64px rgba(96, 45, 38, 0.18);
}
```

- [x] **Step 3: Manual control check**

Run:

```bash
python3 tools/joke_reader_server.py --port 8765
```

Open `http://127.0.0.1:8765/`.

Expected:

- `Right` advances to a new joke.
- `Left` returns to previous joke.
- `Down` marks read.
- `Up` marks unread.
- `Space` or `Enter` expands explanations first-to-last, then collapses last-to-first.
- `A` expands all, then collapses all.
- `F` opens and closes Filter Desk.
- `/` opens help.
- Mouse buttons perform equivalent actions.
- The Regenerate manifest button reloads jokes after Markdown changes without losing read state.

- [x] **Step 4: Commit controls work**

Run:

```bash
git add reader/app.js reader/styles.css
git commit -m "feat: add joke reader controls"
```

## Task 6: Live Wallpaper Polish

**Files:**
- Modify: `reader/index.html`
- Modify: `reader/styles.css`

- [x] **Step 1: Add side-lane meteors to HTML**

Inside each `.meteor-lane` in `reader/index.html`, add five meteor spans:

```html
<span class="meteor meteor-a"></span>
<span class="meteor meteor-b"></span>
<span class="meteor meteor-c"></span>
<span class="meteor meteor-d"></span>
<span class="meteor meteor-e"></span>
```

- [x] **Step 2: Add morphing wave animations and meteor CSS**

Append to `reader/styles.css`:

```css
.wallpaper {
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;
  pointer-events: none;
  background:
    linear-gradient(180deg, rgba(251, 253, 255, 0.98) 0%, rgba(245, 249, 253, 0.94) 60%, rgba(236, 244, 252, 0.96) 100%),
    radial-gradient(circle at 15% 14%, rgba(202, 233, 188, 0.52), transparent 34%),
    radial-gradient(circle at 86% 12%, rgba(50, 222, 212, 0.15), transparent 30%);
}

.waves {
  position: absolute;
  left: -8%;
  right: -8%;
  bottom: -30px;
  width: 116%;
  height: 260px;
  opacity: 0.82;
}

.wave-a {
  fill: rgba(74, 117, 219, 0.18);
  animation: waveA 8s ease-in-out infinite;
}

.wave-b {
  fill: rgba(82, 163, 232, 0.16);
  animation: waveB 10s ease-in-out infinite;
}

.wave-c {
  fill: rgba(50, 222, 212, 0.14);
  animation: waveC 12s ease-in-out infinite;
}

@keyframes waveA {
  0%, 100% { d: path("M0,92 C120,116 218,66 350,88 C478,110 546,158 704,126 C842,98 919,62 1060,92 C1195,121 1286,151 1440,112 L1440,260 L0,260 Z"); }
  50% { d: path("M0,108 C138,72 230,122 356,104 C486,86 592,84 724,116 C870,151 942,132 1076,102 C1216,70 1326,90 1440,126 L1440,260 L0,260 Z"); }
}

@keyframes waveB {
  0%, 100% { d: path("M0,142 C140,116 221,155 354,138 C502,119 574,105 724,132 C872,159 948,178 1084,144 C1228,109 1328,128 1440,150 L1440,260 L0,260 Z"); }
  50% { d: path("M0,132 C122,160 246,116 382,146 C514,176 620,150 744,124 C876,96 962,128 1092,158 C1230,190 1322,146 1440,134 L1440,260 L0,260 Z"); }
}

@keyframes waveC {
  0%, 100% { d: path("M0,184 C124,166 240,195 366,178 C502,160 596,176 724,188 C848,200 956,164 1090,178 C1222,191 1324,210 1440,184 L1440,260 L0,260 Z"); }
  50% { d: path("M0,176 C142,203 254,170 382,186 C524,204 608,216 742,186 C872,156 964,176 1096,194 C1234,213 1328,174 1440,198 L1440,260 L0,260 Z"); }
}

.meteor-lane {
  position: absolute;
  top: 52px;
  bottom: 126px;
  width: min(23vw, 280px);
  overflow: visible;
  mask-image: linear-gradient(180deg, transparent 0%, black 14%, black 86%, transparent 100%);
}

.meteor-lane-left {
  left: 0;
}

.meteor-lane-right {
  right: 0;
}

.meteor {
  position: absolute;
  width: 2px;
  height: 2px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 0 8px rgba(102, 166, 230, 0.75);
  opacity: 0;
  animation: sideFall 10s linear infinite;
}

.meteor::after {
  content: "";
  position: absolute;
  right: 1px;
  top: 1px;
  width: 92px;
  height: 1px;
  transform-origin: right center;
  transform: rotate(-28deg);
  background: linear-gradient(90deg, transparent, rgba(123, 181, 232, 0.55), rgba(255, 255, 255, 0.95));
}

.meteor-a { left: 84%; top: 0%; animation-delay: 0.8s; animation-duration: 9.2s; }
.meteor-b { left: 58%; top: 12%; animation-delay: 3.7s; animation-duration: 10.8s; }
.meteor-c { left: 73%; top: 31%; animation-delay: 6.2s; animation-duration: 12.4s; }
.meteor-d { left: 46%; top: 52%; animation-delay: 9.1s; animation-duration: 11.6s; }
.meteor-e { left: 70%; top: 70%; animation-delay: 12.8s; animation-duration: 13.5s; }

@keyframes sideFall {
  0%, 60% { opacity: 0; transform: translate3d(0, 0, 0); }
  66% { opacity: 0.9; }
  83% { opacity: 0.9; transform: translate3d(-178px, 98px, 0); }
  92%, 100% { opacity: 0; transform: translate3d(-236px, 130px, 0); }
}

@media (prefers-reduced-motion: reduce) {
  .wave,
  .meteor,
  .filter-desk,
  .help-button {
    animation: none;
    transition: none;
  }

  .meteor {
    display: none;
  }
}
```

- [x] **Step 3: Browser visual check**

Run:

```bash
python3 tools/joke_reader_server.py --port 8765
```

Open `http://127.0.0.1:8765/`.

Expected:

- Waves are soft curves near the bottom.
- Meteor activity appears along both sides.
- Meteors do not cross the joke body.
- Focused card remains readable.
- Filter Desk transition still works.

- [x] **Step 4: Commit wallpaper work**

Run:

```bash
git add reader/index.html reader/styles.css
git commit -m "feat: add live reader wallpaper"
```

## Task 7: Final Verification And Launch Notes

**Files:**
- Modify: `00 Start Here/Build Progress.md`
- Create: `00 Start Here/Joke Reader.md`

- [x] **Step 1: Add a reader launch note**

Create `00 Start Here/Joke Reader.md`:

```markdown
---
title: Joke Reader
rating: clean
tags:
  - jokes/reader
  - project/local-tool
related:
  - "[[Build Progress]]"
  - "[[How to Read This Anthology]]"
---

# Joke Reader

The local joke reader shows one joke at a time, shuffles by selected topic ranges, keeps explanations folded until opened, and stores read/unread status in `data/reading-state.json`. It regenerates its joke manifest from Markdown when the server starts, so new notes and jokes become available automatically after restart.

## Launch

From the vault root:

```bash
python3 tools/joke_reader_server.py --port 8765
```

Then open:

```text
http://127.0.0.1:8765/
```

## Controls

- `Right`: next joke.
- `Left`: previous joke.
- `Down`: mark read.
- `Up`: mark unread.
- `Space` or `Enter`: step through explanations.
- `A`: expand or collapse all explanations.
- `F`: switch between Read and Filters.
- `R`: reshuffle.
- `/`: help overlay.

The reader treats `10 Anthology/` and `80 After Dark/` as read-only content sources. Read status is stored separately under `data/`.
```

- [x] **Step 2: Update build progress**

Add a line to `00 Start Here/Build Progress.md` under the table notes:

```markdown
Reader MVP: local server reader added. Launch with `python3 tools/joke_reader_server.py --port 8765`.
```

- [x] **Step 3: Run automated verification**

Run:

```bash
python3 -m unittest tests/test_joke_reader_server.py
python3 tools/joke_reader_server.py --regenerate-manifest
find . -name '*.md' | wc -l
rg '^## .+ \^[a-z0-9-]+$' '10 Anthology' '80 After Dark' | wc -l
rg '^> \[!note\]- Why it works' '10 Anthology' '80 After Dark' | wc -l
rg -o '\[\[[^]]+\]\]' . | wc -l
rg -n '^rating: after-dark' '10 Anthology'
rg -n '^rating: after-dark' '80 After Dark' | wc -l
```

Expected:

- Unit tests pass.
- Manifest generation reports `2301` jokes.
- Markdown file count is at least `120`.
- Joke entry count is at least `2000`.
- `Why it works` count is at least `1200`.
- Wikilink count is at least `5000`.
- `rating: after-dark` in `10 Anthology/` has no output.
- `rating: after-dark` in `80 After Dark/` count is at least `8`.

- [x] **Step 4: Run manual browser verification**

Run:

```bash
python3 tools/joke_reader_server.py --port 8765
```

Open `http://127.0.0.1:8765/`.

Verify:

- One joke appears in Focused Read Mode.
- No topic chips appear inside the reading card.
- Auto-read writes the joke ID into `data/reading-state.json` after 2-3 seconds.
- Refresh keeps read state.
- `Up`, `Down`, `Left`, `Right`, `Space`, `Enter`, `A`, `F`, `R`, and `/` work.
- Mouse controls work for all core actions.
- Filter Desk appears smoothly.
- `?` help button appears in Filter Desk and disappears in Focused Read Mode.
- After-dark content is excluded until explicitly enabled.
- Side-lane meteors do not cross the body text.
- Newly added jokes appear after server restart or manual manifest regeneration and default to unread.

- [x] **Step 5: Commit final reader MVP**

Run:

```bash
git add '00 Start Here/Build Progress.md' '00 Start Here/Joke Reader.md'
git commit -m "docs: add joke reader launch notes"
```

## Self-Review

Spec coverage:

- Local Python server: Task 3.
- Vanilla frontend: Tasks 4-6.
- Manifest generation from Markdown: Task 1 and Task 3.
- Durable file-backed read status: Task 2 and Task 3.
- Focused Read and Filter Desk modes: Tasks 4-5.
- Folded explanations and stepping behavior: Tasks 4-5.
- Keyboard and mouse controls: Task 5.
- Blue Topaz-inspired wallpaper: Task 6.
- After-dark controls: Task 5.
- Verification: Task 7.

Vagueness scan:

- No unresolved filler markers are intended in this plan.

Type consistency:

- Server functions use `build_manifest`, `load_state`, `write_state`, `set_read_state`, `save_manifest`, and `load_manifest` consistently across tests, API code, and plan steps.
