# AGENTS.md

## Vault Context

This folder is an Obsidian vault for a humour anthology plus a local joke-reader web app.

- Main reader notes live in `00 Start Here/`.
- Main joke clusters live in `10 Anthology/`.
- Humour mechanism notes live in `20 Humour Mechanics/`.
- Culture/context notes live in `30 Culture Notes/`.
- Adult or after-dark material lives only in `80 After Dark/`.
- Indexes and reading paths live in `90 Indexes/`.
- Asset placeholders live in `assets/`.
- Reader frontend lives in `reader/`.
- App-owned reader data lives in `data/`.
- Tooling lives in `tools/`.
- Tests live in `tests/`.

Before major work, read:

1. `README.md`
2. `00 Start Here/Build Progress.md`
3. `00 Start Here/Joke Reader.md`

Current status as of 2026-05-12:

- The vault has 2,301 joke entries.
- The vault has 2,301 `Why it works` callouts.
- No `rating: after-dark` entries should appear under `10 Anthology/`.
- `80 After Dark/` has 11 files with `rating: after-dark`.
- The local joke reader MVP is implemented and launched with `python3 tools/joke_reader_server.py --port 8765`.

## Joke Reader Architecture

Keep joke content and read status separate.

- Existing Markdown files are the source of joke content.
- Each joke heading/block ID is the stable joke identifier.
- `tools/joke_reader_server.py` regenerates `data/jokes-manifest.json` from Markdown on server start.
- `data/reading-state.json` stores read/unread status.
- The reader updates app-owned JSON files, not anthology Markdown.
- Generated data files are ignored by git.
- `80 After Dark/` content remains excluded unless the reader explicitly enables after-dark options.

Read-state shape:

```json
{
  "programming-and-debugging-the-honest-debugger-001": {
    "read": true,
    "read_at": "2026-05-12T14:30:00+00:00"
  }
}
```

## Obsidian Markdown Rules

- Use Obsidian-flavoured Markdown with wikilinks for internal vault links.
- Keep joke entries in the existing format:

```markdown
## Short Title ^stable-block-id

> Joke text.

Links: [[Topic Note]] · [[Mechanism Note]] · [[Tone Note]]

> [!note]- Why it works
> Explanation hidden by default.

> [!tip]- English to notice
> Short language note.
```

- Keep collapsed callouts using `> [!type]- Title`.
- Do not remove existing block IDs; reader and index links depend on them.
- Keep after-dark material out of `10 Anthology/`.
- Do not add hateful or dehumanizing jokes about protected classes.
- Do not include sexual content involving minors.
- Keep adult sexual humour suggestive rather than graphic.

## Verification Commands

Run relevant checks after content or tooling changes:

```bash
find . -name '*.md' | wc -l
rg '^## .+ \^[a-z0-9-]+$' '10 Anthology' '80 After Dark' | wc -l
rg '^> \[!note\]- Why it works' '10 Anthology' '80 After Dark' | wc -l
rg -o '\[\[[^]]+\]\]' . | wc -l
rg -n '^rating: after-dark' '10 Anthology'
rg -n '^rating: after-dark' '80 After Dark' | wc -l
```

Expected full-MVP thresholds:

- Markdown files: at least 120.
- Joke entries: at least 2,000.
- `Why it works` callouts: at least 1,200.
- Wikilinks: at least 5,000.
- `rating: after-dark` in `10 Anthology/`: no output.
- `rating: after-dark` in `80 After Dark/`: at least 8.

## Math Formatting In Markdown

When writing Markdown with math:

- Inline math: use `$...$` for short expressions within sentences.
- Block math: use `$$...$$` with the delimiters on their own separate lines.

Correct:

```markdown
The solution is given by
$$
x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}
$$
where $a$, $b$, $c$ are coefficients.
```

Incorrect: `The solution is $$x = \frac{-b}{2a}$$` with delimiters inline with text.

## Working Notes

- The vault currently has a `.git` directory; do not change git history or push unless the user asks.
- Prefer focused edits that preserve the anthology's existing structure.
- Do not overwrite generated or user-edited content without checking the existing file first.
- Keep `tools/joke_reader_server.py`, `tools/generate_humour_anthology.py`, and `tests/test_joke_reader_server.py`; they are useful project tooling, not cleanup targets.
