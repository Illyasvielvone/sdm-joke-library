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
