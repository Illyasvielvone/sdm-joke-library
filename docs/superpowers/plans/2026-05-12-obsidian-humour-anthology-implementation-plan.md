# Obsidian Humour Anthology Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a resumable, text-first Obsidian humour anthology with at least 2,000 joke entries, collapsed explanations, strong wikilinks, technical topic coverage, separated after-dark material, and verification checkpoints.

**Architecture:** The vault is plain Obsidian Markdown organized into folders, hub notes, indexed maps, and heavily linked joke entries. Work is split into checkpointed stages so a session can stop cleanly before time limits and resume by reading `00 Start Here/Build Progress.md` plus this plan.

**Tech Stack:** Obsidian-flavoured Markdown, YAML frontmatter, wikilinks, block IDs, collapsed callouts, shell verification commands using `find`, `rg`, and `wc`.

---

## Session-Limit Strategy

The work is intentionally staged. Each stage must end with:

- Updated `00 Start Here/Build Progress.md`.
- A fresh joke-entry count.
- A fresh markdown-file count.
- A short note of the next stage to run.

Do not start a new content stage if the session is near its limit. Use this gate:

- If a visible quota/session meter shows about `80%` or more used, or about `20%` or less remaining, stop after the latest completed checkpoint.
- If a quota warning appears, stop after the latest completed checkpoint.
- If the agent cannot see actual session usage, do not pretend to know it. Prefer finishing the current checkpoint and asking the user before starting another long content stage.
- If the user has explicitly approved a multi-stage unattended run, continue through checkpoints until the environment interrupts or a quota warning appears.

On resume, read:

1. `docs/superpowers/specs/2026-05-12-obsidian-humour-anthology-design.md`
2. `docs/superpowers/plans/2026-05-12-obsidian-humour-anthology-implementation-plan.md`
3. `00 Start Here/Build Progress.md`

The folder is not a git repository. Do not initialize git unless the user asks. Use progress notes and verification output as checkpoints.

## File Map

Create or modify these groups:

- `00 Start Here/`: reader guide, rating system, source/adaptation note, build progress.
- `10 Anthology/01 Everyday Life/`: everyday, food, money, health, travel, queues, sleep, domestic life.
- `10 Anthology/02 Work & Office/`: meetings, email, office politics, managers, HR language, remote work, interviews, support.
- `10 Anthology/03 Tech & Internet/`: software, meme culture, social media, group chats, algorithms, AI, privacy, comments, old/new internet, tech support.
- `10 Anthology/04 Engineering & CS/`: CS, programming/debugging, algorithms, AI/ML, software engineering, hardware/electronics, electrical engineering, embedded systems, circuits/signals/control, labs/test equipment, maths for engineers, project life, academic engineering humour.
- `10 Anthology/05 Relationships/`: dating apps, first dates, couples, friendships, texting, expectations, compliments/insults, breakups.
- `10 Anthology/06 Language & Wordplay/`: puns, idioms, literal meanings, misheard English, grammar, polite insults, ambiguous signs, translation trouble.
- `10 Anthology/07 Regional Humour/`: British, American, Australian, Canadian, Irish, regional mechanics, class/accent, global English.
- `10 Anthology/08 Forms/`: one-liners, dialogue jokes, story jokes, anti-jokes, comebacks, observational bits.
- `10 Anthology/09 Mood/`: wholesome, dry/deadpan, absurd/surreal, mildly dark, friendly sarcasm, cringe/awkward, comfortably cynical.
- `20 Humour Mechanics/`: mechanism hub notes linked from joke entries.
- `30 Culture Notes/`: culture and communication hub notes linked from joke entries.
- `80 After Dark/`: separated after-dark wing and index.
- `90 Indexes/`: maps, trails, and curated reading paths.
- `assets/`: empty folders reserved for the separate post-MVP image pass.

## Joke Entry Format

Every joke entry in `10 Anthology/` and `80 After Dark/` should use this shape:

```markdown
## Short Title ^short-title

> Joke text.

Links: [[Topic Note]] · [[Mechanism Note]] · [[Tone Note]]

> [!note]- Why it works
> One or two sentences. Hidden by default.

> [!tip]- English to notice
> One sentence about phrasing, implication, register, or idiom.
```

Use `> [!info]- Cultural context` only when useful. Do not force every joke to have three callouts.

## Safety And Taste Rules

- Keep the main anthology free of `after-dark` entries.
- Put rude, sexual-reference, dark, taboo, and chaotic internet material under `80 After Dark/`.
- Do not include hateful or dehumanizing jokes about protected classes.
- Do not include sexual content involving minors.
- Keep adult sexual humour suggestive rather than graphic.
- Use content warnings in after-dark frontmatter.

## Stage Targets

These numbers are planning targets. The final verified requirement is at least 2,000 joke entries.

| Stage | Output | Target New Joke Entries | Cumulative Target |
|---|---|---:|---:|
| 0 | Scaffold, templates, progress note | 0 | 0 |
| 1 | Start notes, core indexes, empty hubs | 0 | 0 |
| 2 | Engineering & CS cluster | 325-425 | 325-425 |
| 3 | Tech, internet, work clusters | 550-700 | 875-1,125 |
| 4 | Everyday, relationships, language clusters | 550-700 | 1,425-1,825 |
| 5 | Regional, forms, mood clusters | 350-500 | 1,775-2,325 |
| 6 | After Dark wing | 175-300 | 1,950-2,625 |
| 7 | Mechanics, culture notes, indexes | 50-150 examples | 2,000+ |
| 8 | Verification and cleanup | 0 | 2,000+ |

## Verification Commands

Run these at every stage checkpoint from `/path/to/repo`.

```bash
find . -name '*.md' | wc -l
```

Expected after full MVP: at least `120`.

```bash
rg '^## .+ \^[a-z0-9-]+$' '10 Anthology' '80 After Dark' | wc -l
```

Expected after full MVP: at least `2000`.

```bash
rg '^> \[!note\]- Why it works' '10 Anthology' '80 After Dark' | wc -l
```

Expected after full MVP: at least `1200`.

```bash
rg -o '\[\[[^]]+\]\]' . | wc -l
```

Expected after full MVP: at least `5000`.

```bash
rg -n '^rating: after-dark' '10 Anthology'
```

Expected after full MVP: no output.

```bash
rg -n '^rating: after-dark' '80 After Dark' | wc -l
```

Expected after full MVP: at least `8`.

## Task 0: Create Scaffold And Progress Tracking

**Files:**
- Create: `00 Start Here/Start Here.md`
- Create: `00 Start Here/How to Read This Anthology.md`
- Create: `00 Start Here/Rating System.md`
- Create: `00 Start Here/Source and Adaptation Notes.md`
- Create: `00 Start Here/Build Progress.md`
- Create directories listed in the File Map.

- [ ] **Step 0.1: Create the directory tree**

Create all top-level and subfolder directories:

```text
00 Start Here/
10 Anthology/01 Everyday Life/
10 Anthology/02 Work & Office/
10 Anthology/03 Tech & Internet/
10 Anthology/04 Engineering & CS/
10 Anthology/05 Relationships/
10 Anthology/06 Language & Wordplay/
10 Anthology/07 Regional Humour/
10 Anthology/08 Forms/
10 Anthology/09 Mood/
20 Humour Mechanics/
30 Culture Notes/
80 After Dark/
90 Indexes/
assets/covers/
assets/memes/
assets/references/
```

- [ ] **Step 0.2: Write the four reader starter notes**

Create the starter notes with frontmatter, the reading purpose, rating descriptions, source/adaptation policy, and links to key indexes.

- [ ] **Step 0.3: Write `Build Progress.md`**

Use this table:

```markdown
# Build Progress

Updated: 2026-05-12

| Stage | Status | Joke Count | Markdown Files | Notes |
|---|---|---:|---:|---|
| 0 Scaffold | in-progress | 0 | 0 | Creating folder structure and starter notes. |
| 1 Hubs and indexes | pending | 0 | 0 |  |
| 2 Engineering & CS | pending | 0 | 0 |  |
| 3 Tech, internet, work | pending | 0 | 0 |  |
| 4 Everyday, relationships, language | pending | 0 | 0 |  |
| 5 Regional, forms, mood | pending | 0 | 0 |  |
| 6 After Dark | pending | 0 | 0 |  |
| 7 Mechanics, culture, indexes | pending | 0 | 0 |  |
| 8 Verification | pending | 0 | 0 |  |

Next stage: Stage 1 Hubs and indexes.
```

- [ ] **Step 0.4: Run checkpoint commands**

Run the markdown-file count and joke-entry count. Update `Build Progress.md`.

## Task 1: Create Hubs, Empty Indexes, And Link Vocabulary

**Files:**
- Create all notes in `20 Humour Mechanics/`.
- Create all notes in `30 Culture Notes/`.
- Create all notes in `90 Indexes/`.
- Modify: `00 Start Here/Start Here.md`
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 1.1: Create mechanism hub notes**

Create these files with frontmatter, a short definition, `## Best Examples`, and `## Related`:

```text
20 Humour Mechanics/Misdirection.md
20 Humour Mechanics/Rule of Three.md
20 Humour Mechanics/Double Meanings.md
20 Humour Mechanics/Puns & Homophones.md
20 Humour Mechanics/Understatement.md
20 Humour Mechanics/Overstatement.md
20 Humour Mechanics/Sarcasm & Irony.md
20 Humour Mechanics/Deadpan.md
20 Humour Mechanics/Anti-Jokes.md
20 Humour Mechanics/Callback.md
20 Humour Mechanics/Escalation.md
20 Humour Mechanics/Bathos.md
20 Humour Mechanics/The Unsaid Part.md
20 Humour Mechanics/Literal-Mindedness.md
20 Humour Mechanics/Social Awkwardness.md
20 Humour Mechanics/Incongruity.md
20 Humour Mechanics/Debugging.md
```

- [ ] **Step 1.2: Create culture hub notes**

Create these files with frontmatter, a short orientation, `## Useful Patterns`, and `## Related`:

```text
30 Culture Notes/British vs American Tone.md
30 Culture Notes/Internet Generations.md
30 Culture Notes/Meme Literacy.md
30 Culture Notes/Technical Project Culture.md
30 Culture Notes/Engineering Communication.md
30 Culture Notes/Workplace Small Talk.md
30 Culture Notes/Dating App Humour.md
30 Culture Notes/Politeness and Insults.md
30 Culture Notes/Self-Deprecation.md
30 Culture Notes/Complaining as Bonding.md
30 Culture Notes/American Optimism vs British Pessimism.md
30 Culture Notes/Why Native Speakers Find This Funny.md
```

- [ ] **Step 1.3: Create index shells**

Create these files with frontmatter and empty sections ready to fill:

```text
90 Indexes/Start With These 50.md
90 Indexes/Best One-Liners.md
90 Indexes/Best Dialogue Jokes.md
90 Indexes/Jokes by Mood.md
90 Indexes/Jokes by Rating.md
90 Indexes/Jokes by Mechanism.md
90 Indexes/Jokes by Topic.md
90 Indexes/Engineering & CS Map.md
90 Indexes/Internet Culture Map.md
90 Indexes/British Humour Trail.md
90 Indexes/American Humour Trail.md
90 Indexes/After Dark Map.md
```

- [ ] **Step 1.4: Run checkpoint commands**

Run the markdown-file count, joke-entry count, and wikilink count. Update `Build Progress.md`.

## Task 2: Generate Engineering And CS Cluster

**Files:**
- Create all files in `10 Anthology/04 Engineering & CS/`.
- Modify: `90 Indexes/Engineering & CS Map.md`
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 2.1: Create technical anthology notes**

Create these files with 20-35 joke entries each:

```text
10 Anthology/04 Engineering & CS/Computer Science.md
10 Anthology/04 Engineering & CS/Programming and Debugging.md
10 Anthology/04 Engineering & CS/Algorithms and Data Structures.md
10 Anthology/04 Engineering & CS/AI and Machine Learning.md
10 Anthology/04 Engineering & CS/Software Engineering Culture.md
10 Anthology/04 Engineering & CS/Hardware and Electronics.md
10 Anthology/04 Engineering & CS/Electrical Engineering.md
10 Anthology/04 Engineering & CS/Embedded Systems and Microcontrollers.md
10 Anthology/04 Engineering & CS/Circuits, Signals, and Control.md
10 Anthology/04 Engineering & CS/Labs, Prototypes, and Test Equipment.md
10 Anthology/04 Engineering & CS/Maths for Engineers.md
10 Anthology/04 Engineering & CS/Engineering Project Life.md
10 Anthology/04 Engineering & CS/Academic Engineering Humour.md
```

Each file must link to at least three of:

```text
[[Debugging]]
[[Misdirection]]
[[The Unsaid Part]]
[[Deadpan]]
[[Technical Project Culture]]
[[Engineering Communication]]
[[Software Engineering Culture]]
```

- [ ] **Step 2.2: Fill `Engineering & CS Map.md`**

Add links to every technical note plus 30-50 direct links to strong technical joke block IDs.

- [ ] **Step 2.3: Run checkpoint commands**

Run all verification commands except the final expected thresholds. Update `Build Progress.md` with cumulative counts.

## Task 3: Generate Tech, Internet, And Work Clusters

**Files:**
- Create all files in `10 Anthology/03 Tech & Internet/`.
- Create all files in `10 Anthology/02 Work & Office/`.
- Modify: `90 Indexes/Internet Culture Map.md`
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 3.1: Create tech and internet notes**

Create these files with 20-30 joke entries each:

```text
10 Anthology/03 Tech & Internet/Technology & Software.md
10 Anthology/03 Tech & Internet/Internet & Meme Culture.md
10 Anthology/03 Tech & Internet/Social Media Behaviour.md
10 Anthology/03 Tech & Internet/Group Chats.md
10 Anthology/03 Tech & Internet/Algorithms Know Too Much.md
10 Anthology/03 Tech & Internet/AI Assistants.md
10 Anthology/03 Tech & Internet/Privacy and Passwords.md
10 Anthology/03 Tech & Internet/Online Comments.md
10 Anthology/03 Tech & Internet/Old Internet vs New Internet.md
10 Anthology/03 Tech & Internet/Tech Support.md
```

- [ ] **Step 3.2: Create work and office notes**

Create these files with 20-30 joke entries each:

```text
10 Anthology/02 Work & Office/Meetings.md
10 Anthology/02 Work & Office/Email and Slack.md
10 Anthology/02 Work & Office/Office Politics.md
10 Anthology/02 Work & Office/Managers and Deadlines.md
10 Anthology/02 Work & Office/HR and Corporate Language.md
10 Anthology/02 Work & Office/Remote Work.md
10 Anthology/02 Work & Office/Job Interviews.md
10 Anthology/02 Work & Office/Customer Support.md
```

- [ ] **Step 3.3: Fill `Internet Culture Map.md`**

Add links to meme and internet notes plus 30-50 direct links to joke block IDs.

- [ ] **Step 3.4: Run checkpoint commands**

Run all verification commands except the final expected thresholds. Update `Build Progress.md`.

## Task 4: Generate Everyday, Relationships, And Language Clusters

**Files:**
- Create all files in `10 Anthology/01 Everyday Life/`.
- Create all files in `10 Anthology/05 Relationships/`.
- Create all files in `10 Anthology/06 Language & Wordplay/`.
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 4.1: Create everyday life notes**

Create these files with 18-28 joke entries each:

```text
10 Anthology/01 Everyday Life/Commuting & Public Transport.md
10 Anthology/01 Everyday Life/Food & Restaurants.md
10 Anthology/01 Everyday Life/Shopping & Money.md
10 Anthology/01 Everyday Life/Health & Fitness.md
10 Anthology/01 Everyday Life/Weather & Small Talk.md
10 Anthology/01 Everyday Life/Home & Chores.md
10 Anthology/01 Everyday Life/Family & Neighbours.md
10 Anthology/01 Everyday Life/Travel & Hotels.md
10 Anthology/01 Everyday Life/Queues, Forms, and Appointments.md
10 Anthology/01 Everyday Life/Sleep & Morning Routines.md
10 Anthology/01 Everyday Life/Everyday Irritations.md
```

- [ ] **Step 4.2: Create relationship notes**

Create these files with 18-28 joke entries each:

```text
10 Anthology/05 Relationships/Dating Apps.md
10 Anthology/05 Relationships/First Dates.md
10 Anthology/05 Relationships/Couples and Arguments.md
10 Anthology/05 Relationships/Friendship Banter.md
10 Anthology/05 Relationships/Texting and Miscommunication.md
10 Anthology/05 Relationships/Family Expectations.md
10 Anthology/05 Relationships/Compliments and Insults.md
10 Anthology/05 Relationships/Breakups and Moving On.md
```

- [ ] **Step 4.3: Create language and wordplay notes**

Create these files with 18-28 joke entries each:

```text
10 Anthology/06 Language & Wordplay/Puns and Wordplay.md
10 Anthology/06 Language & Wordplay/Idioms Gone Wrong.md
10 Anthology/06 Language & Wordplay/Literal Meanings.md
10 Anthology/06 Language & Wordplay/Misheard English.md
10 Anthology/06 Language & Wordplay/Grammar Pedantry.md
10 Anthology/06 Language & Wordplay/Polite Insults.md
10 Anthology/06 Language & Wordplay/Ambiguous Signs.md
10 Anthology/06 Language & Wordplay/Translation Trouble.md
```

- [ ] **Step 4.4: Run checkpoint commands**

Run all verification commands except the final expected thresholds. Update `Build Progress.md`.

## Task 5: Generate Regional, Form, And Mood Clusters

**Files:**
- Create all files in `10 Anthology/07 Regional Humour/`.
- Create all files in `10 Anthology/08 Forms/`.
- Create all files in `10 Anthology/09 Mood/`.
- Modify: `90 Indexes/British Humour Trail.md`
- Modify: `90 Indexes/American Humour Trail.md`
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 5.1: Create regional humour notes**

Create these files with 16-26 joke entries each:

```text
10 Anthology/07 Regional Humour/British Dry Humour.md
10 Anthology/07 Regional Humour/American Casual Humour.md
10 Anthology/07 Regional Humour/Australian Casual Humour.md
10 Anthology/07 Regional Humour/Canadian Politeness.md
10 Anthology/07 Regional Humour/Irish Storytelling.md
10 Anthology/07 Regional Humour/Regional Stereotype Mechanics.md
10 Anthology/07 Regional Humour/Class and Accent Humour.md
10 Anthology/07 Regional Humour/Global English Confusions.md
```

- [ ] **Step 5.2: Create form notes**

Create these files with 20-35 joke entries each:

```text
10 Anthology/08 Forms/One-Liners.md
10 Anthology/08 Forms/Dialogue Jokes.md
10 Anthology/08 Forms/Story Jokes.md
10 Anthology/08 Forms/Anti-Jokes.md
10 Anthology/08 Forms/Comebacks & Banter.md
10 Anthology/08 Forms/Observational Bits.md
```

- [ ] **Step 5.3: Create mood notes**

Create these files with 18-28 joke entries each:

```text
10 Anthology/09 Mood/Wholesome Humour.md
10 Anthology/09 Mood/Dry and Deadpan.md
10 Anthology/09 Mood/Absurd and Surreal.md
10 Anthology/09 Mood/Mildly Dark Humour.md
10 Anthology/09 Mood/Sarcastic but Friendly.md
10 Anthology/09 Mood/Cringe and Awkward.md
10 Anthology/09 Mood/Comfortably Cynical.md
```

- [ ] **Step 5.4: Fill British and American trail notes**

Add 20-40 direct joke links to each trail note.

- [ ] **Step 5.5: Run checkpoint commands**

Run all verification commands except the final expected thresholds. Update `Build Progress.md`.

## Task 6: Generate The After Dark Wing

**Files:**
- Create all files in `80 After Dark/`.
- Modify: `90 Indexes/After Dark Map.md`
- Modify: `90 Indexes/Jokes by Rating.md`
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 6.1: Create after-dark notes**

Create these files with `rating: after-dark`, content warnings, and 18-35 joke entries each:

```text
80 After Dark/After Dark Index.md
80 After Dark/Dark Humour.md
80 After Dark/Crude & Rude.md
80 After Dark/Sexual Humour.md
80 After Dark/Political & Taboo.md
80 After Dark/Mean Comebacks.md
80 After Dark/Offensive But Common Online Patterns.md
80 After Dark/Internet Chaos.md
80 After Dark/Cynical Work Jokes.md
80 After Dark/Awkward Adult Situations.md
80 After Dark/Bad Taste Explained.md
```

- [ ] **Step 6.2: Fill after-dark maps**

Fill `80 After Dark/After Dark Index.md`, `90 Indexes/After Dark Map.md`, and the after-dark section of `90 Indexes/Jokes by Rating.md`.

- [ ] **Step 6.3: Run checkpoint commands**

Run all verification commands. Confirm no `rating: after-dark` appears under `10 Anthology/`. Update `Build Progress.md`.

## Task 7: Fill Mechanics, Culture Notes, And Global Indexes

**Files:**
- Modify all files in `20 Humour Mechanics/`.
- Modify all files in `30 Culture Notes/`.
- Modify all files in `90 Indexes/`.
- Modify: `00 Start Here/Build Progress.md`

- [ ] **Step 7.1: Add best-example links to mechanism notes**

Each mechanism note should include 10-25 direct links to joke block IDs from across the vault.

- [ ] **Step 7.2: Add culture-note examples**

Each culture note should include 5-15 direct links to joke block IDs and concise explanations of the cultural pattern.

- [ ] **Step 7.3: Fill global indexes**

Fill:

```text
90 Indexes/Start With These 50.md
90 Indexes/Best One-Liners.md
90 Indexes/Best Dialogue Jokes.md
90 Indexes/Jokes by Mood.md
90 Indexes/Jokes by Rating.md
90 Indexes/Jokes by Mechanism.md
90 Indexes/Jokes by Topic.md
```

- [ ] **Step 7.4: Run checkpoint commands**

Run all verification commands. Update `Build Progress.md`.

## Task 8: Final Verification And Cleanup

**Files:**
- Modify: `00 Start Here/Build Progress.md`
- Modify any malformed markdown notes found during verification.

- [ ] **Step 8.1: Run final file count**

Run:

```bash
find . -name '*.md' | wc -l
```

Expected: at least `120`.

- [ ] **Step 8.2: Run final joke count**

Run:

```bash
rg '^## .+ \^[a-z0-9-]+$' '10 Anthology' '80 After Dark' | wc -l
```

Expected: at least `2000`.

- [ ] **Step 8.3: Run final collapsed-callout count**

Run:

```bash
rg '^> \[!note\]- Why it works' '10 Anthology' '80 After Dark' | wc -l
```

Expected: at least `1200`.

- [ ] **Step 8.4: Run final wikilink count**

Run:

```bash
rg -o '\[\[[^]]+\]\]' . | wc -l
```

Expected: at least `5000`.

- [ ] **Step 8.5: Verify after-dark separation**

Run:

```bash
rg -n '^rating: after-dark' '10 Anthology'
```

Expected: no output.

Run:

```bash
rg -n '^rating: after-dark' '80 After Dark' | wc -l
```

Expected: at least `8`.

- [ ] **Step 8.6: Spot-check markdown**

Open or inspect representative notes from:

```text
10 Anthology/04 Engineering & CS/
10 Anthology/03 Tech & Internet/
10 Anthology/01 Everyday Life/
20 Humour Mechanics/
30 Culture Notes/
80 After Dark/
90 Indexes/
```

Confirm that frontmatter, joke headings, block IDs, wikilinks, and collapsed callouts render as intended.

- [ ] **Step 8.7: Update progress note to complete**

Update `00 Start Here/Build Progress.md` with final counts and state that the text MVP is complete. Add a final line:

```markdown
Next optional stage: limited image pass for meme/culture notes, pending user approval.
```

## Resume Protocol

If work stops mid-project:

1. Read `00 Start Here/Build Progress.md`.
2. Run the joke-entry count command.
3. Compare the count with the stage target table.
4. Continue at the first stage marked `pending` or `in-progress`.
5. Do not redo completed stages unless verification reveals missing files or malformed markdown.

## Optional Future Stage: Limited Image Pass

Do not start this stage during the text MVP. Ask the user first. If approved, create a separate plan for:

- A small number of existing meme images for personal reference.
- Section cover images.
- Simple caption-card images.
- Obsidian embeds under `assets/memes/` and `assets/covers/`.
