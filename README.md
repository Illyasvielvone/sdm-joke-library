# SDM Joke Library

An Obsidian humour anthology with a local joke-reader web app.

The vault contains 2,301 joke entries across clean anthology notes and a separated after-dark section. Each joke uses a stable Obsidian block ID, folded explanation callouts, and wikilinks to topic, mechanism, culture, tone, and reading-path notes.

## Open The Vault

Clone or download the repository, then open the repository folder as an Obsidian vault.

Start with:

- `00 Start Here/Start Here.md`
- `00 Start Here/How to Read This Anthology.md`
- `00 Start Here/Joke Reader.md`
- `90 Indexes/Start With These 50.md`

## Local Joke Reader

Run the local reader from the vault root:

```bash
python3 tools/joke_reader_server.py --port 8765
```

Then open:

```text
http://127.0.0.1:8765/
```

Useful URLs:

```text
http://127.0.0.1:8765/?mode=filter
http://127.0.0.1:8765/api/health
```

The reader:

- regenerates `data/jokes-manifest.json` from Markdown on server start;
- stores read/unread status in `data/reading-state.json`;
- keeps anthology Markdown read-only;
- excludes `80 After Dark/` unless after-dark options are enabled;
- supports keyboard controls for next/previous, read/unread, explanations, filters, reshuffle, and help.

Generated reader data is intentionally ignored by git.

## One-Click Launchers (macOS)

Two equivalent launchers at the vault root start the reader in one step. Both auto-pick the first free port in `8765..8775`, open the URL in your default browser, and stop the server cleanly when you close them.

- `Open Joke Reader.command` — double-click to launch. A Terminal window stays open as the stop handle; close it (or `Ctrl-C`) to kill the server.
- `Joke Reader.app` — double-click to launch. A Dock icon is the stop handle; `Cmd-Q` (or right-click the Dock icon → Quit) kills the server.

First-time launch on macOS: Finder may refuse with "unidentified developer". Right-click the launcher and choose **Open** once — macOS will remember and let you double-click it thereafter.

Editing the launchers: `Open Joke Reader.command` is a plain bash script and opens in any text editor. `Joke Reader.app` is a compiled AppleScript bundle; open it in **Script Editor** (built into macOS, in `/System/Applications/Utilities/`). Both files are heavily commented.

## Reader Controls

- `Right`: next joke.
- `Left`: previous joke.
- `Down`: mark read.
- `Up`: mark unread.
- `Space` or `Enter`: step through explanation callouts.
- `A`: expand or collapse all explanations.
- `F`: switch between focused read mode and filter mode.
- `R`: reshuffle the current queue.
- `/`: open help.

## Repository Structure

```text
jokes/
├── 00 Start Here/              # Orientation notes and build progress
├── 10 Anthology/               # Main clean joke clusters
│   ├── 01 Everyday Life/
│   ├── 02 Work & Office/
│   ├── 03 Tech & Internet/
│   ├── 04 Engineering & CS/
│   ├── 05 Relationships/
│   ├── 06 Language & Wordplay/
│   ├── 07 Regional Humour/
│   ├── 08 Forms/
│   └── 09 Mood/
├── 20 Humour Mechanics/        # Mechanism notes (puns, callbacks, bathos, ...)
├── 30 Culture Notes/           # Cultural/context notes linked from jokes
├── 80 After Dark/              # Adult or after-dark material only
├── 90 Indexes/                 # Maps, trails, and curated reading paths
├── reader/                     # Vanilla HTML/CSS/JS joke-reader frontend
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── tools/                      # Python generator and local reader server
│   ├── generate_humour_anthology.py
│   └── joke_reader_server.py
├── tests/                      # Unit tests for reader parsing, state, API
│   └── test_joke_reader_server.py
├── data/                       # App-owned generated reader files (gitignored)
├── docs/                       # Additional project documentation
├── assets/                     # Covers, memes, and reference placeholders
├── Joke Reader.app/            # macOS one-click launcher (AppleScript bundle)
├── Open Joke Reader.command    # macOS one-click launcher (bash script)
├── AGENTS.md                   # Instructions for AI coding agents
└── README.md
```

Top-level folder roles:

- `00 Start Here/`: orientation notes and build progress.
- `10 Anthology/`: main clean joke clusters, organised by theme.
- `20 Humour Mechanics/`: mechanism notes linked from jokes.
- `30 Culture Notes/`: cultural/context notes linked from jokes.
- `80 After Dark/`: adult or after-dark material only.
- `90 Indexes/`: maps, trails, and curated paths.
- `reader/`: vanilla HTML/CSS/JavaScript joke-reader frontend.
- `tools/`: Python generator and local reader server.
- `tests/`: unit tests for reader parsing, state, and API helpers.
- `assets/`: placeholders for future covers, memes, and references.
- `data/`: app-owned generated reader files, ignored except `.gitkeep`.

## Verification

Run the reader tests:

```bash
python3 -m unittest tests/test_joke_reader_server.py
```

Run vault integrity checks:

```bash
find . -name '*.md' | wc -l
rg '^## .+ \^[a-z0-9-]+$' '10 Anthology' '80 After Dark' | wc -l
rg '^> \[!note\]- Why it works' '10 Anthology' '80 After Dark' | wc -l
rg -o '\[\[[^]]+\]\]' . | wc -l
rg -n '^rating: after-dark' '10 Anthology'
rg -n '^rating: after-dark' '80 After Dark' | wc -l
```

Expected thresholds:

- Markdown files: at least 120.
- Joke entries: at least 2,000.
- `Why it works` callouts: at least 1,200.
- Wikilinks: at least 5,000.
- `rating: after-dark` in `10 Anthology/`: no output.
- `rating: after-dark` in `80 After Dark/`: at least 8.

## Notes For GitHub

The repository is self-contained and uses only Python standard-library code for the local reader server. No package installation is required for the reader.

Local/generated files intentionally not committed:

- `.obsidian/`
- `.superpowers/`
- `.DS_Store`
- Python `__pycache__/`
- `data/jokes-manifest.json`
- `data/reading-state.json`
