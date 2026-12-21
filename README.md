# Suno Prompt Toolkit

A standalone, standard-library-only Python toolkit for building Suno prompts
that actually sound like what you asked for. No install, no dependencies, no
account, no connection to Suno — it builds the prompt text, you paste it into
Suno Custom Mode.

## Try it in your browser

**[Open the Suno Prompt Studio](https://fenrir-luma.github.io/suno-prompt-toolkit/app/)** — no install, no account.

Pick from 100 genres, 100 moods, and 100 exclusions; paste your own lyrics (kept word for word) or a theme; get copy-paste Style, Exclude Styles, and staged Lyrics blocks with a plain-language checker. The never-repeat shuffle rerolls the flavour while your genre, voice, tempo, and lyrics stay locked — fingerprinted and remembered on your device, so the same prompt never comes back twice there. Twelve accent & voice packs, A/B variants, shareable setup links, a saved-builds shelf, and a teaching layer that explains why every choice works.

Then finish the track in the same app: the **mastering studio** scans your
MP3/WAV entirely on your device — nothing is uploaded — diagnoses common
AI-track problems (mud, metallic harshness, fizz, collapsed dynamics),
masters with corrective and dynamic EQ, de-essing, glue compression,
mid-side mono bass and a lookahead true-peak limiter that lands your
loudness target, and explains every move. Reference-track matching,
album mode, platform loudness prediction, level-matched A/B, and WAV/MP3
export are included. It is automatic mastering, not a human mastering
engineer. Add it to your home screen and it works offline after the
first visit.

Built from two tools that grew up together:

- **Luma Musician v2.0** — phase-based prompt generation across 25 genres.
- **Cyberwolf Fenrir** (engine v3.1, toolkit v7) — the Suno v6 prompt engine: build, validate, refine,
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

## Docs

- [docs/getting-started.md](docs/getting-started.md) — install nothing,
  build your first prompt, learn the workflow.
- [docs/how-suno-turns-words-into-music.md](docs/how-suno-turns-words-into-music.md) —
  what Suno has actually said about how prompts become music, what is
  informed inference, and what is still unknown. Researched 2026-11-28.

## Files

| File | What it is |
|---|---|
| `suno_toolkit_complete.py` | The whole toolkit in one file. The editable source of truth. |
| `suno_toolkit_rockstar.py` | Standalone Rockstar module: 13 genre templates, song structures, album roles, setlist arcs. Also wired into the complete file as Section 7 — use either. |
| `build_complete.py` | Rebuilds the runnable `suno_toolkit.pyz` package from the complete file. |
| `docs/` | Guides: getting started, and how Suno turns words into music. |
| `docs/app/index.html` | The Suno Prompt Studio web app: prompt builder, teaching layer, and mastering studio (live on GitHub Pages). |
| `docs/app/sw.js` | Service worker: offline support for the studio. |
| `docs/app/assets/` | App manifest and icon for home-screen install. |
| `docs/README.md` | Docs index. |
| `LICENSE` | MIT licence for this project (see `THIRD_PARTY_NOTICES.md` for the bundled MP3 encoder). |
| `THIRD_PARTY_NOTICES.md` | Third-party licence notices (lamejs/LAME, LGPL). |
| `examples/earworm-spec.json` | A finished track spec (pop rock, 124 BPM) to build and learn from. |
| `examples/monolith-spec.json` | Doom/sludge metal instrumental (72 BPM, A minor). |
| `examples/mudslide-spec.json` | Grunge metal instrumental (100 BPM, E minor drop D). |
| `examples/mudslide-vocal-spec.json` | Same track with lyrics, male low half-spoken vocal. |

## Quickstart

Requires Python 3.10+. Nothing to install.

```bash
# See what it can do
python3 suno_toolkit_complete.py demo

# Check a track spec (scores, density, refinement, craft)
python3 suno_toolkit_complete.py engine build --spec-file examples/earworm-spec.json --output earworm-prompt.txt --md earworm-prompt.md
# (build output includes the full check: scores, density, refinement, craft)

```

`engine build` writes the prompt text plus a Markdown file with labelled
code blocks for each Suno field (Style of Music, Exclude Styles, Lyrics),
settings, notes, and validation — ready to copy-paste.

Other commands: `compose`, `check`, `density`, `extras`, `voices`,
`luma-demo`, `craft`, `rockstar`, `selftest`. Run any command without arguments to see
its usage. The Rockstar commands are `rockstar demo`, `rockstar genres`,
and `rockstar spec --genre … --tempo …` — see
[docs/getting-started.md](docs/getting-started.md).

## Rebuilding the package

```bash
python3 build_complete.py
```

This verifies the v6 markers in the complete file and rebuilds
`suno_toolkit.pyz`, the single-file runnable package.

## The full music suite

Beyond the prompt builder and mastering studio, the app now includes
Luma-guided rooms for the whole creator workflow, all on-device:

- **Lyric Lab** — syllable counts, rhyme schemes, chorus consistency,
  hook and singability checks before you spend a generation.
- **Chord & Key Studio** — modes, diatonic palettes, progression
  presets with playback, transpose, capo, and Suno-ready outputs
  (a strong hint for Suno, never a guarantee).
- **Structure Map** — your song's sections as a timeline with an
  energy curve and alternative maps.
- **Cover Studio** — art prompts per image generator plus a canvas
  finisher with typography, safe zones, and 3000×3000 export.
- **Release Kit** — TikTok/YouTube copy with platform limits,
  distributor metadata, AI-disclosure checklist, release planner.
- **Practice Room** — metronome, tap tempo, reference tones, mic
  tuner (audio never leaves the device), vocal warmups.
- **Influence Mixer** — blend up to three genres, moods, and accent
  packs with influence sliders into your own sound. No artist-clone
  prompting, by design: your influences, your flavour.
- **Descriptor Labs** — describe a feeling or set the axes, get
  mood/energy/vibe/beat/voice word sets that drop into your build.
- **Storyboard Studio** — eight shots from your song's sections,
  paste-ready image and video prompts with camera detail.
- **Track-to-Prompt** — upload a track, get a style prompt drafted
  from measured bands, dynamics, tempo and key estimates (labelled).
- **DJ Deck** — two decks from your own files, crossfader, filter,
  3-band EQ, BPM estimate and beatmatch, all on-device.
- **Multitrack Recorder** — record and overdub parts in the browser,
  mix down to WAV. Audio never leaves the device.

## Make it your own

Fork this repo and enable GitHub Pages (Settings → Pages → deploy from
`main`, `/docs` folder) and you have your own copy of the studio at
`https://<your-username>.github.io/suno-prompt-toolkit/app/` — prompt
builder, teaching layer, mastering studio, and suite rooms included.
Note the Luma voice clips and artwork are carved out of the MIT
licence (see `AUDIO-LICENSE.md`) — replace them in a fork. Everything runs
in the visitor's browser: no server, no account, no uploads, and no
keys or credentials anywhere in the code, so a fork exposes nothing of
yours or theirs. Saved builds and never-repeat memory live in each
visitor's own browser storage. Note the bundled MP3 encoder's LGPL
terms in `THIRD_PARTY_NOTICES.md` if you redistribute.

## Scope notes

- The Python toolkit does not connect to Suno, sign in to Suno, generate
  audio, or spend Suno credits. It writes prompt text; you generate in
  Suno. The web studio additionally masters audio files you provide,
  entirely on your device.
- Character voices (Angus, Umbra, Deacon, Ray, Len, Vex) are built the same
  way as everything else: a consistent vocal description, signature carrier,
  tempo, modes, and structure laws, repeated every track.
- The Rockstar module is wired into the complete file as Section 7
  (v7, 2026-12-11) and also ships standalone.

## License

MIT. See `LICENSE`. The bundled lamejs MP3 encoder inside the web studio
is LGPL — see `THIRD_PARTY_NOTICES.md`.
