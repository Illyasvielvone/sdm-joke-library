# Joke Reader Design

Date: 2026-05-12

## Purpose

Build a local web reader for the humour anthology that makes the existing vault more pleasant to read. The reader should show one joke at a time, support random reading by selected topic ranges, preserve durable read/unread state in local files, and keep explanation callouts folded until the reader asks for them.

The MVP is a separate local website launched from this vault. It should not edit anthology Markdown while reading. The existing Markdown files remain the source of joke content, and app-owned read state lives in `data/reading-state.json`.

## Scope

The MVP includes:

- A Python local server launched from the vault.
- A vanilla HTML/CSS/JavaScript frontend.
- Manifest generation from Markdown jokes in `10 Anthology/` and `80 After Dark/`.
- Durable file-backed read status in `data/reading-state.json`.
- Focused one-joke reading mode.
- Filter Desk mode for topic ranges, read-state filters, queue stats, and after-dark controls.
- Folded explanation callouts that can be expanded one by one or all at once.
- Keyboard and mouse controls for all core actions.
- Blue Topaz-inspired live background with soft morphing waves and side-lane meteor effects.

The MVP excludes:

- Browser-only state as the source of truth.
- Editing joke content from the reader.
- A full Vite/React app.
- An Obsidian community plugin.
- Cloud sync, accounts, or multi-device conflict handling.

## Architecture

Use approach A for the MVP: a Python local server plus static frontend assets.

Proposed file layout:

```text
reader/
  index.html
  styles.css
  app.js
data/
  jokes-manifest.json
  reading-state.json
tools/
  joke_reader_server.py
```

The server will serve the reader at a local address such as `http://127.0.0.1:8765/`. It will expose API endpoints for loading the manifest, reading current state, marking jokes read/unread, and regenerating the manifest from Markdown.

The architecture should keep the core concepts portable:

- The parser turns vault Markdown into a structured joke manifest.
- The state layer owns `data/reading-state.json`.
- The frontend reads manifest/state from APIs and never treats browser storage as authoritative.

This leaves a clean upgrade path:

- Later B: replace the frontend with Vite/React while keeping the same API and data files.
- Later C: reuse manifest/state logic inside an Obsidian plugin.

## Data Model

The stable joke identifier is the existing Obsidian block ID on each joke heading. It is the caret-prefixed suffix after the joke title:

```markdown
## Temporary Variable With Confidence ^programming-and-debugging-temporary-variable-with-confidence-002
```

Each manifest item should include enough information for filtering and display:

```json
{
  "id": "programming-and-debugging-temporary-variable-with-confidence-002",
  "title": "Temporary Variable With Confidence",
  "body": "I labelled the temporary variable `temporary`.\nIt is now older than two project managers.",
  "source_path": "10 Anthology/04 Engineering & CS/Programming and Debugging.md",
  "rating": "mixed",
  "section": "10 Anthology",
  "topic_path": ["04 Engineering & CS", "Programming and Debugging"],
  "links": ["Debugging", "Understatement", "Engineering Communication"],
  "callouts": [
    {
      "type": "note",
      "title": "Why it works",
      "body": "The line stays emotionally flat while the situation is clearly unreasonable."
    },
    {
      "type": "tip",
      "title": "English to notice",
      "body": "The phrase sounds calm on the surface, which lets the irritation sit underneath."
    }
  ],
  "after_dark": false
}
```

Read state stays separate:

```json
{
  "programming-and-debugging-temporary-variable-with-confidence-002": {
    "read": true,
    "read_at": "2026-05-12T14:30:00+10:00"
  }
}
```

`data/jokes-manifest.json` may be regenerated. `data/reading-state.json` must be preserved.

The local server should regenerate `data/jokes-manifest.json` from Markdown on each launch so newly added jokes, topics, and notes are picked up automatically. It should also expose a manual regenerate action through the API/UI. New jokes appear unread by default because they will not yet have entries in `data/reading-state.json`.

## Markdown Parsing

The parser should scan Markdown files under `10 Anthology/` and `80 After Dark/`.

For each note:

- Read YAML frontmatter when present.
- Capture note-level `rating`.
- Treat any file under `80 After Dark/` as `after_dark: true`.
- Treat joke headings of the form `## Title ^block-id` as joke starts.
- Capture quote body lines immediately after the heading as the joke body.
- Capture the `Links:` line as display/filter metadata.
- Capture collapsed callouts in their original order:
  - `> [!note]- Why it works`
  - `> [!tip]- English to notice`
  - `> [!info]- Cultural context`
- Stop a joke when the next joke heading begins.

The parser must preserve block IDs and should report duplicate IDs as an error instead of silently overwriting entries.

## Reading Flow

The default screen is Focused Read Mode:

- Show one joke at a time.
- Do not show topic tags or chips inside the main reading card.
- Place the title higher in the card.
- Give the joke body the largest visual space.
- Place folded explanations lower in the card.
- Keep `Why it works`, `English to notice`, and `Cultural context` folded by default.
- Auto-mark the joke as read after it has been visible for about 2-3 seconds.
- Allow the user to undo auto-read by marking the joke unread.

The queue should normally choose from unread jokes that match the current filters. Read jokes should not appear again unless the user enables a read-state filter that includes them.

Session history should allow the user to go back to earlier jokes without requiring them to re-enter filter choices.

## Filter Desk

Filter Desk Mode is the steering surface. It should be available through a smooth animated mode switch from Focused Read Mode.

Filter Desk should provide:

- Topic and folder range selection.
- Read-state filter: unread only, read only, or all.
- Shuffle/random queue controls.
- Queue counts and simple progress stats.
- After-dark controls.
- A visible `?` help button.

After-dark behavior:

- After-dark content is excluded by default.
- The default after-dark entry point is a separate mode that includes only `80 After Dark/`.
- An advanced explicit toggle can mix after-dark items into the normal queue.
- When after-dark is active, the UI should clearly label the mode.

## Controls

Every keyboard action must have a visible mouse/touch fallback.

Keyboard controls:

- `Right`: next unread/random joke from the current queue.
- `Left`: previous joke in session history.
- `Down`: mark current joke read immediately.
- `Up`: mark current joke unread.
- `Space` or `Enter`: step through explanation callouts.
- `A`: expand all explanations if any are collapsed; collapse all if all are expanded.
- `F`: switch between Focused Read Mode and Filter Desk Mode.
- `R`: reshuffle the queue using current filters.
- `/`: open the help overlay. The UI may label this as `?` because users expect question mark for help.

Explanation stepping:

- If all callouts are collapsed, `Space` or `Enter` expands the first callout.
- Repeated presses expand callouts from first to last.
- Once all callouts are open, repeated presses collapse callouts from last to first.
- Direct mouse clicks on individual callout headers toggle that callout.

Mouse/touch controls:

- Previous.
- Next.
- Mark read.
- Mark unread.
- Reshuffle.
- Mode switch.
- Individual explanation toggles.
- Expand/collapse all explanations.
- Help overlay in Filter Desk.

## Visual Design

The reader should be inspired by the local Blue Topaz Obsidian theme, especially the light workspace, soft green accents, translucent surfaces, and animated waves. It should not copy the whole Obsidian application chrome.

Focused Read Mode:

- Wide central reading card.
- Minimal visible chrome.
- No tag chips in the reading card.
- Title above, joke body centered, explanations below.
- 8px border radius for cards and controls unless a specific control calls for a circle.

Live wallpaper:

- Use soft SVG waves with morphing Bezier paths.
- Avoid polygonal or angular wave edges.
- Keep the main wave activity near the lower part of the screen.
- Add a soft ambient glow around the wave area.
- Add sparse-to-medium meteor activity mainly in left and right side lanes.
- Keep the central reading zone protected so meteors do not cross the joke body.
- Tune meteor density and timing during polish; the current direction is right, but needs refinement.
- Respect `prefers-reduced-motion` by reducing or disabling wave and meteor animation.

Mode transition:

- Switching between Read and Filters should be smooth.
- The Filter Desk controls, including the `?` help button, should appear/disappear with the mode transition.
- Focused mode should keep help chrome hidden to reduce distraction.

## Persistence And Error Handling

`data/reading-state.json` is the source of read status.

Rules:

- If `data/reading-state.json` is missing, create it as `{}`.
- If state JSON is malformed, do not overwrite it automatically.
- Report malformed state in the UI with a clear message.
- State writes use an atomic write: write temp file, flush, then replace.
- Marking read/unread updates only the target joke ID.
- The manifest is regenerated from Markdown on server launch and can also be regenerated manually from the UI/API.
- If no jokes match filters, show an empty state with a button to loosen filters.
- The reader must treat `10 Anthology/` and `80 After Dark/` as read-only content sources. Read/unread changes must be written only to app-owned data files such as `data/reading-state.json`, not back into anthology Markdown.

## Testing Strategy

Automated tests should cover parser and state behavior.

Parser tests:

- Joke headings with block IDs become stable joke IDs.
- Joke body quote lines are extracted correctly.
- Multiple callouts are extracted in order.
- Frontmatter rating is captured.
- Files under `80 After Dark/` are flagged as after-dark.
- Duplicate block IDs produce an error.

State tests:

- Missing state file initializes cleanly.
- Marking read writes `read: true` and `read_at`.
- Marking unread updates only that joke's state.
- Malformed JSON is not overwritten silently.
- Atomic write path preserves a valid previous file if a write fails.

Manual browser checks:

- Focused mode opens with one joke and no topic chips in the card.
- Auto-read after 2-3 seconds writes to `data/reading-state.json`.
- Refresh preserves read state from file.
- `Up`, `Down`, `Left`, `Right`, `Space`, `Enter`, `A`, `F`, `R`, and `/` work.
- Mouse controls provide fallback for all keyboard actions.
- Explanation stepping opens first to last and collapses last to first.
- Filters exclude read jokes by default.
- After-dark stays excluded until explicitly enabled.
- Mode switch animation is smooth.
- Wallpaper motion does not cover the joke body.
- Reduced-motion mode is usable.

## Open Follow-Up After MVP

Possible later improvements:

- Vite/React frontend if the interface grows beyond comfortable vanilla JavaScript.
- Obsidian plugin implementation using the same manifest and read-state concepts.
- Generated reading progress notes under `90 Indexes/Reading Progress/`.
- More polished VFX controls for meteor density and animation intensity.
