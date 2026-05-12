import json
import tempfile
import unittest
from http import HTTPStatus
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

    def test_reset_state_clears_file(self):
        with tempfile.TemporaryDirectory() as temp:
            state_path = Path(temp) / "reading-state.json"
            reader.write_state(
                state_path,
                {
                    "first": {"read": True, "read_at": "2026-05-12T00:00:00+00:00"},
                    "second": {"read": False, "read_at": None},
                },
            )

            state = reader.reset_state(state_path)

            self.assertEqual(state, {})
            self.assertEqual(json.loads(state_path.read_text(encoding="utf-8")), {})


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

    def test_reset_payload_validation(self):
        reader.validate_reset_payload({"confirm": True})
        with self.assertRaises(reader.StateError):
            reader.validate_reset_payload({"confirm": False})
        with self.assertRaises(reader.StateError):
            reader.validate_reset_payload({})
