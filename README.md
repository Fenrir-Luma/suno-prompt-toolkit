# Suno Prompt Toolkit

A standalone, standard-library-only Python toolkit for building Suno prompts
that actually sound like what you asked for. No install, no dependencies, no
account, no connection to Suno — it builds the prompt text, you paste it into
Suno Custom Mode.

Built from two tools that grew up together:

- **Luma Musician v2.0** — phase-based prompt generation across 25 genres.
- **Cyberwolf Fenrir v3.1** — the v6 prompt engine: build, validate, refine,
  and check Suno prompts, with a Prompt Integrity Score.

## What is the unified v6 format?

Every track is built the same way:

- A **spec-sheet header** in Lyrics (vocal spec, an ANCHOR gear line, and
  tagged blocks for mood, key, tempo, structure, instrumentation, sound
  design, dynamics, production, and cinematic quality) above
- **conductor staging** — cue lines, bracket commands, mood lines, and
  per-section vocals that tell each instrument when to play and when to wait.
- **Style** names the same gear briefly, so Style and Lyrics reinforce one
  rig. **Exclude Styles** still adds something extra.

The rules that came out of listening, not theory: Style at 500–750
characters (past ~750 it gets muddy), Lyrics used nearly to the 5,000 cap
with a few hundred spare, blank lines between sections, at most five
descriptors per cue, one effect or one voice per section, and gear anchors
(a real amp, a real mic, a real drum kit) instead of generic adjectives.
Specificity is the defence against generic Suno sounds.

## Files

| File | What it is |
|---|---|
| `suno_toolkit_complete.py` | The whole toolkit in one file. The editable source of truth. |
| `suno_toolkit_rockstar.py` | Standalone Rockstar module: 13 genre templates, song structures, album roles, setlist arcs. Not wired into the complete file yet — use it on its own. |
| `build_complete.py` | Rebuilds the runnable `suno_toolkit.pyz` package from the complete file. |
| `examples/earworm-spec.json` | A finished track spec (pop rock, 124 BPM) to build and learn from. |

## Quickstart

Requires Python 3.10+. Nothing to install.

```bash
# See what it can do
python3 suno_toolkit_complete.py demo

# Check a track spec (scores, density, refinement, craft)
python3 suno_toolkit_complete.py full-check --spec-file examples/earworm-spec.json

# Build the prompt files for Suno Custom Mode
python3 suno_toolkit_complete.py engine build \
  --spec-file examples/earworm-spec.json \
  --output earworm-prompt.txt \
  --md earworm-prompt.md
```

`engine build` writes the prompt text plus a Markdown file with labelled
code blocks for each Suno field (Style of Music, Exclude Styles, Lyrics),
settings, notes, and validation — ready to copy-paste.

Other commands: `compose`, `check`, `density`, `extras`, `voices`,
`luma-demo`, `craft`, `selftest`. Run any command without arguments to see
its usage.

## Rebuilding the package

```bash
python3 build_complete.py
```

This verifies the v6 markers in the complete file and rebuilds
`suno_toolkit.pyz`, the single-file runnable package.

## Scope notes

- This toolkit does not connect to Suno, sign in to Suno, generate audio,
  or spend Suno credits. It writes prompt text. You generate in Suno.
- Character voices (Angus, Umbra, Deacon, Ray, Len, Vex) are built the same
  way as everything else: a consistent vocal description, signature carrier,
  tempo, modes, and structure laws, repeated every track.
- The Rockstar module is standalone. Wiring it into the complete file is a
  separate step.

## License

MIT. See `LICENSE`.
