# Obsidian Humour Anthology Design

## Purpose

Build a large Obsidian-style markdown anthology of English jokes for long-term reading and language exposure. The vault should feel like a fun readable collection first, not a classroom workbook. English-learning value comes from light, optional explanations of humour, phrasing, tone, and culture.

The first milestone is a text-first MVP with at least 2,000 joke entries. Images are deferred until the text vault is complete, then added selectively to meme and culture notes only after the user approves an image pass.

## Target Reader Experience

The reader opens a note and sees jokes immediately. Explanations are hidden in collapsed Obsidian callouts, so the first read is not spoiled by analysis.

Each joke entry should be compact:

```markdown
## The Update ^the-update

> My laptop said it needed five minutes to update.
> That was three governments ago.

Links: [[Technology & Software]] · [[Escalation]] · [[Deadpan]] · [[Internet & Meme Culture]]

> [!note]- Why it works
> The joke exaggerates a familiar annoyance: software updates feel endless.

> [!tip]- English to notice
> “That was three governments ago” is a comic way to imply that something took absurdly long.
```

The vault should reward browsing. A reader can move from a joke to a topic note, from a topic to a humour mechanism, from a mechanism to related examples, and from there into another anthology note.

## Scope

The MVP includes:

- At least 2,000 joke entries.
- Around 120-180 markdown notes.
- A main anthology plus a clearly separated after-dark wing.
- First-class topic coverage for engineering, computer science, electrical engineering, electronics, hardware, embedded systems, debugging, lab work, and technical project culture.
- Collapsed explanations for most jokes.
- Heavy use of Obsidian wikilinks.
- Block IDs for notable jokes so index notes can link directly to specific entries.
- Rating metadata and content warnings where needed.
- Index and map notes for browsing by topic, mood, mechanism, rating, and starting path.

The MVP excludes:

- A complete image gallery.
- Manual collection of thousands of sourced jokes from the web.
- Deep academic humour theory.
- Live tracking of current meme trends.

## Folder Architecture

```text
00 Start Here/
10 Anthology/
20 Humour Mechanics/
30 Culture Notes/
80 After Dark/
90 Indexes/
assets/
```

Recommended substructure:

```text
00 Start Here/
  Start Here.md
  How to Read This Anthology.md
  Rating System.md
  Source and Adaptation Notes.md
```

```text
10 Anthology/
  01 Everyday Life/
  02 Work & Office/
  03 Tech & Internet/
  04 Engineering & CS/
  05 Relationships/
  06 Language & Wordplay/
  07 Regional Humour/
  08 Forms/
  09 Mood/
```

Recommended notes for `10 Anthology/04 Engineering & CS/`:

```text
Computer Science.md
Programming and Debugging.md
Algorithms and Data Structures.md
AI and Machine Learning.md
Software Engineering Culture.md
Hardware and Electronics.md
Electrical Engineering.md
Embedded Systems and Microcontrollers.md
Circuits, Signals, and Control.md
Labs, Prototypes, and Test Equipment.md
Maths for Engineers.md
Engineering Project Life.md
Academic Engineering Humour.md
```

```text
20 Humour Mechanics/
  Misdirection.md
  Rule of Three.md
  Double Meanings.md
  Puns & Homophones.md
  Understatement.md
  Overstatement.md
  Sarcasm & Irony.md
  Deadpan.md
  Anti-Jokes.md
  Callback.md
  Escalation.md
  Bathos.md
  The Unsaid Part.md
  Literal-Mindedness.md
  Social Awkwardness.md
  Incongruity.md
```

```text
30 Culture Notes/
  British vs American Tone.md
  Internet Generations.md
  Meme Literacy.md
  Technical Project Culture.md
  Engineering Communication.md
  Workplace Small Talk.md
  Dating App Humour.md
  Politeness and Insults.md
  Self-Deprecation.md
  Complaining as Bonding.md
  American Optimism vs British Pessimism.md
  Why Native Speakers Find This Funny.md
```

```text
80 After Dark/
  After Dark Index.md
  Dark Humour.md
  Crude & Rude.md
  Sexual Humour.md
  Political & Taboo.md
  Mean Comebacks.md
  Offensive But Common Online Patterns.md
  Internet Chaos.md
```

```text
90 Indexes/
  Start With These 50.md
  Best One-Liners.md
  Best Dialogue Jokes.md
  Jokes by Mood.md
  Jokes by Rating.md
  Jokes by Mechanism.md
  Jokes by Topic.md
  Engineering & CS Map.md
  Internet Culture Map.md
  British Humour Trail.md
  American Humour Trail.md
  After Dark Map.md
```

```text
assets/
  covers/
  memes/
  references/
```

## Content Ratings

The anthology supports the full range of humour, but browsing boundaries must be clear.

Ratings:

- `clean`: safe, witty, no strong swearing or sexual content.
- `adult`: swearing, cynicism, dating, and mild dark humour allowed.
- `after-dark`: rude, dark, sexual, political, taboo, or chaotic internet humour that should not appear casually in the main flow.
- `mixed`: note-level rating for notes containing both `clean` and `adult` entries, but no `after-dark` entries.

After-dark material lives under `80 After Dark/`. Main anthology notes may link to after-dark notes only with explicit labels.

Example frontmatter:

```yaml
---
title: Dark Humour
rating: after-dark
tags:
  - jokes/after-dark
  - humour/dark
content_warnings:
  - dark
  - crude
  - taboo
related:
  - "[[After Dark Index]]"
  - "[[Rating System]]"
---
```

## Note Template

Every major note uses frontmatter, a short orientation, a linked navigation section, and joke entries.

```markdown
---
title: Technology & Software
rating: mixed
tags:
  - jokes/technology
  - humour/deadpan
  - english/culture
related:
  - "[[Internet & Meme Culture]]"
  - "[[Work & Office]]"
  - "[[Misdirection]]"
---

# Technology & Software

Short orientation paragraph.

Related: [[Internet & Meme Culture]] · [[Work & Office]] · [[Deadpan]] · [[Misdirection]]

## Jokes

## The Update ^the-update

> Joke text.

Links: [[Technology & Software]] · [[Escalation]] · [[Deadpan]]

> [!note]- Why it works
> Optional explanation, hidden by default.

> [!tip]- English to notice
> Optional language note, hidden by default.

> [!info]- Cultural context
> Optional culture note, hidden by default.
```

## Linking Model

Obsidian links are the main structure, not decoration. Each joke should usually link to:

- One topic note, such as `[[Technology & Software]]`.
- One or two mechanism notes, such as `[[Misdirection]]` or `[[Escalation]]`.
- One tone note, such as `[[Deadpan]]`.
- One culture or language note when useful, such as `[[Meme Literacy]]` or `[[Politeness and Insults]]`.

Index notes should link directly to specific joke block IDs where useful:

```markdown
- [[Technology & Software#^the-update]]
```

Mechanism notes should act as mini maps:

```markdown
# Misdirection

Misdirection is when the setup leads toward one interpretation, then the punchline forces another.

## Best Examples

- [[Technology & Software#^the-update]]
- [[Work & Office#^the-meeting]]
- [[Internet & Meme Culture#^the-algorithm-knows]]

## Related Mechanics

- [[Double Meanings]]
- [[The Unsaid Part]]
- [[Escalation]]
```

## Content Sources

Use a mixed strategy:

- Mostly original jokes written for this anthology.
- Adapted classic structures where appropriate.
- Internet and meme culture explained through original examples, markdown reconstructions, and occasional sourced references.
- Avoid copying large blocks of copyrighted text into the vault.

The source model should be transparent enough for personal tracking. A `Source and Adaptation Notes.md` note should explain that most entries are original or adapted for study and entertainment.

## Meme And Internet Culture

Internet culture is a significant section, not the whole goal. It should teach durable meme grammar rather than chase every current trend.

Topics include:

- POV jokes.
- “Me when...” formats.
- “Nobody:” formats.
- Ironic overstatement.
- Fake corporate voice.
- Algorithm jokes.
- Group chat humour.
- Screenshots-as-humour, explained in markdown.
- Old internet vs new internet.
- Dead memes and why they become funny again.
- Generational slang as comedy, used carefully.

Images are postponed until after the text MVP and require a separate approval checkpoint. Later image work can include:

- A small number of existing meme images for personal reference.
- Generated or original section covers.
- Simple caption-card images for selected internet notes.
- Obsidian embeds such as `![[assets/memes/example.png|500]]`.

## Engineering And Technical Topics

Engineering, computer science, electrical engineering, and electronics are first-class anthology areas because they match the reader's interests. These notes should mix jokes that are broadly readable with more technical jokes that reward domain knowledge.

Topics include:

- Programming, debugging, null references, race conditions, recursion, naming, and code review.
- Algorithms, complexity jokes, data structures, caches, and sorting.
- Software engineering culture: meetings, estimates, requirements, deployment, tickets, and legacy systems.
- AI and machine learning jokes, including prompt culture, overfitting, evaluation, and model behaviour.
- Hardware and electronics: components, soldering, PCBs, breadboards, sensors, connectors, power supplies, and datasheets.
- Electrical engineering: impedance, grounding, signals, noise, control systems, filters, oscilloscopes, and lab equipment.
- Embedded systems: microcontrollers, firmware, timing bugs, serial logs, interrupts, and low-level debugging.
- Engineering education: labs, exams, group projects, proofs, approximations, and notation.

Technical explanations should still be hidden in collapsed callouts. They should clarify the technical premise only enough to make the humour land, not become full lessons.

Example link pattern:

```markdown
Links: [[Embedded Systems and Microcontrollers]] · [[Debugging]] · [[The Unsaid Part]] · [[Engineering Project Life]]
```

## Scale Plan

The target is at least 2,000 joke entries. A practical distribution:

- 55-75 general anthology notes with 15-30 jokes each.
- 15-25 engineering, CS, electrical, and electronics notes with 20-35 jokes each.
- 20-30 humour mechanism notes with 3-10 examples each.
- 15-25 culture notes with 5-15 examples each.
- 10-20 after-dark notes with 15-40 jokes each.
- 20-40 index, map, and trail notes.

The exact count can vary as long as the final vault reaches 2,000 entries and remains easy to browse.

## Quality Bar

The anthology should be:

- Fun to read before studying.
- Clear about tone and rating.
- Strongly linked.
- Useful for advanced English exposure.
- Not over-explained on first view.
- Organized enough to read for months.

Explanations should be short. The joke should remain the main event.

## Verification

Before considering the MVP complete:

- Count markdown files.
- Count joke headings or joke IDs.
- Check that collapsed callouts use valid Obsidian syntax, such as `> [!note]- Why it works`.
- Check that key index notes exist.
- Check that the engineering and technical topic notes exist and are represented in `Engineering & CS Map.md`.
- Check that `80 After Dark/` is separate and clearly labelled.
- Check that important notes have frontmatter.
- Check that wikilinks are present throughout the corpus.
- Spot-check several notes for readable formatting in Obsidian.

## Implementation Sequence

1. Create folder structure and starter notes.
2. Create shared note templates and rating/index conventions.
3. Generate main anthology notes in batches.
4. Generate humour mechanism notes and link them from jokes.
5. Generate culture notes and link them from jokes.
6. Generate after-dark notes under `80 After Dark/`.
7. Generate index/map/trail notes.
8. Run structural verification.
9. Ask the user whether to start a limited image pass after the text MVP is complete.
