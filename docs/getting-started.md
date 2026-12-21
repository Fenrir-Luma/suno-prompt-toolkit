# Getting Started with the Suno Prompt Toolkit

No install. No account. No connection to Suno. You need Python 3.10+ and
this repo. The toolkit writes prompt text; you paste it into Suno Custom
Mode yourself and generate there.

## Your first prompt (2 minutes)

```bash
# 1. See what the toolkit can do
python3 suno_toolkit_complete.py demo

# 2. Build a finished track from an example spec
python3 suno_toolkit_complete.py engine build \
  --spec-file examples/earworm-spec.json \
  --output earworm-prompt.txt \
  --md earworm-prompt.md
```

`engine build` writes two files:

- `earworm-prompt.txt` — the prompt text.
- `earworm-prompt.md` — the copy-paste version, with labelled code blocks
  for each Suno field (Style of Music, Exclude Styles, Lyrics), plus
  settings, notes, and validation.

Open the `.md`, copy each block into the matching Suno Custom Mode field,
and generate. Keep Variety at 0 when you want to compare takes.

## The workflow

1. **Write a spec** — a small JSON file describing the track: title, genre,
   tempo, moods, vocal, instruments, production, arrangement, ending,
   exclude list, delivery, and sections with lyric lines. See
   `examples/` for finished ones.
2. **Build it** — `engine build --spec-file your-spec.json` renders the
   Style, Exclude, and Lyrics fields and runs the checks.
3. **Read the validation** — Fenrir (rule compliance), density
   (singability at the tempo), refinement (formatting), and craft
   (songwriting conventions). Scores are different checks, not one
   verdict; if they disagree, that disagreement is a listening
   question, not a reason to rewrite.
4. **Listen to both takes** — Suno returns two versions. Compare them
   before changing anything. One change at a time.

## The unified v6 format

Every track is built the same way:

- A **spec-sheet header** in Lyrics — vocal spec, an ANCHOR gear line,
  and tagged blocks for mood, key, tempo, structure, instrumentation,
  sound design, dynamics, production, and cinematic quality — above
- **conductor staging** — cue lines, bracket commands, mood lines, and
  per-section vocals that tell each instrument when to play and when
  to wait.

Style names the same gear briefly, so Style and Lyrics reinforce one
rig. Exclude Styles still adds something extra.

Rules that came out of listening, not theory:

- Style at **500–750 characters** (past ~750 it gets muddy).
- Lyrics used nearly to the 5,000 cap with a few hundred spare
  (unified target under 4,700).
- Blank lines between sections. At most five descriptors per cue.
- One effect or one voice per section.
- Gear anchors (a real amp, a real mic, a real drum kit) instead of
  generic adjectives. Specificity is the defence against generic
  Suno sounds.
- Bracket tags are direction; parentheses are sung text.
- Dismiss an instrument by leaving it out, not by writing a
  negative in Style.

## Commands

| Command | What it does |
|---|---|
| `demo` | Combined Luma + Fenrir demo. |
| `compose --genre … --mood … --title … --tempo …` | Build a prompt from genre/mood/theme. |
| `check --style … --exclude … --lyrics …` | Score a prompt you already have. |
| `density --lyrics-file … --bpm …` | Syllable-to-BPM singability check. |
| `extras demo` / `extras blend …` | Weighted style blending and other extras. |
| `engine demo` / `engine build --spec-file …` | Build prompts from a structured spec. |
| `voices demo` / `voices build …` | Character voice creator. |
| `craft demo` / `craft check …` / `craft plan …` | Songwriting craft checks and form planner. |
| `rockstar demo` / `rockstar genres` / `rockstar spec …` | Genre templates, Style builder, track specs, album/setlist tools. |
| `full-check --style … --lyrics-file … --bpm …` | All checks on one prompt. |
| `luma-demo` | Luma Musician demo on its own. |
| `selftest` | The toolkit's own checks (56 checks). |

Run any command without arguments to see its usage.

## Rockstar: plan a track, an album, a setlist

The Rockstar module is wired into the complete file as Section 7
(and still ships standalone as `suno_toolkit_rockstar.py`).

```bash
# List the 13 genre templates with their BPM ranges
python3 suno_toolkit_complete.py rockstar genres

# Build an engine-compatible spec for a track (structure only —
# lyrics are yours; empty sections come back with a note, not
# invented lines)
python3 suno_toolkit_complete.py rockstar spec \
  --genre alternative_rock --tempo 120 --title "Rise Up"
```

It also has album roles (opener, track 3 single, track 7 midpoint,
track 10 peak, closer), a setlist energy arc, a songwriting
checklist, and Track / Album / Setlist / Library models with JSON
export/import and search. See `rockstar demo` for a tour.

## Examples

| Spec | What it is | Validation (engine build) |
|---|---|---|
| `examples/earworm-spec.json` | Pop rock earworm, 124 BPM, G major — a song about a song stuck in your head | Fenrir 98, density 100, refinement 100, craft 100 |
| `examples/monolith-spec.json` | Doom/sludge metal instrumental, 72 BPM, A minor — slow and crushing | Fenrir 100, density 100, refinement 100, craft 100 |
| `examples/mudslide-spec.json` | Grunge metal instrumental, 100 BPM, E minor drop D | Fenrir 100, density 100, refinement 100, craft 100 |
| `examples/mudslide-vocal-spec.json` | Same track with lyrics, male low half-spoken vocal | Fenrir 94, density 100, refinement 100, craft 90 |

The two lower scores on the Mudslide vocal version are deliberate:
Fenrir's three TIPs are about even line lengths the lyricist chose
to keep, and craft notes the title is never sung and the chorus has
five lines — both deliberate. Build any of them the same way as
Earworm above.

## Rebuilding the package

```bash
python3 build_complete.py
```

This verifies the v6/v7 markers in the complete file and rebuilds
`suno_toolkit.pyz`, the single-file runnable package:

```bash
python3 suno_toolkit.pyz engine build --spec-file examples/monolith-spec.json
```

## Scope notes

- This toolkit does not connect to Suno, sign in to Suno, generate
  audio, or spend Suno credits. It writes prompt text. You generate
  in Suno.
- Scores are checks, not listening verdicts. Nothing here predicts
  how a song will sound — listen to both takes.
