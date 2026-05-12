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


def reset_state(path: Path = STATE_PATH) -> dict[str, Any]:
    state: dict[str, Any] = {}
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


def validate_reset_payload(payload: Any) -> None:
    if not isinstance(payload, dict) or payload.get("confirm") is not True:
        raise StateError("Reset request must include confirm: true")


class JokeReaderHandler(SimpleHTTPRequestHandler):
    server_version = "JokeReader/0.1"

    def __init__(self, *args: Any, directory: str | None = None, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(READER_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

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
            if path == "/api/state/reset":
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                validate_reset_payload(payload)
                self.send_json(reset_state(STATE_PATH))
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
