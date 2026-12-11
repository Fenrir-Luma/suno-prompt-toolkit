# How Suno Turns Words Into Music

Researched 2026-11-28. This page condenses the research report into what
matters for prompting. It keeps three buckets strictly apart: **confirmed**
(Suno said it, or it is in Suno's own published material), **informed
inference** (best fit to the evidence, not confirmed), and **speculation**
(unverified, do not repeat as fact).

The short answer: **Suno has never published an architecture paper or a
detailed technical explanation of its music models.** Everything below
about the internals is either Suno's own general statements, or inference
from the one technical artefact Suno did publish.

## Confirmed: what Suno has actually published

### No architecture paper, no model card, no patent

No Suno-authored paper, model card, or technical blog post describing
the Chirp music models (v2–v6) was found in any search, and no Suno Inc.
patent attributable to the company was found. What Suno publishes is
product release notes and blog posts that describe *capabilities*
(better vocals, 8-minute songs, stems) in marketing language, with no
architecture, codec, parameter count, or training recipe.

### Bark — the one technical artefact

Bark (April 2023, MIT, [github.com/suno-ai/bark](https://github.com/suno-ai/bark))
is a GPT-style transformer over EnCodec audio tokens: text → semantic
tokens → coarse EnCodec tokens → fine tokens → EnCodec decoder at
24 kHz. Its README says plainly that Bark is the text-to-speech-plus
model, *not* the music model — and that it does not distinguish speech
from music. It is the closest thing to a technical window into how
Suno thinks about audio, and it is not the song model.

### The CEO's own account

CEO Mikey Shulman, in interviews, describes the approach in general
terms:

- The breakthrough was **compressing audio very efficiently**.
- The method is **learned audio tokenization followed by transformer
  next-token prediction** — "let me predict the next tiny little bit
  of audio."
- The model **models everything as raw sound** — a 48 kHz float32
  waveform. "The models don't know that there's vocals and
  instruments… it's just a sound wave."
- The models are **"pretty small"** — generation has to stream at
  least as fast as listening, which limits model size. Music is "not
  a scale problem"; progress comes from research and **human-preference
  data / RL** aligning the model to taste.
- The prompt pipeline uses **various LLMs**: one writes the lyrics,
  another expands the style description into a set of cues the audio
  model can understand. Then the audio model "take[s] in all of that
  information and just produce[s] sound."

Sources: [Sequoia interview](https://sequoiacap.com/podcast/sunos-mikey-shulman-everyone-can-make-music-now),
[Latent Space wiki summary](https://latent.space/wiki/suno-a28a9d16/).

### Lyrics vs. style — two different jobs

In Suno's own account, the two inputs go through *different* stages:

- **Lyrics** are the words to be sung. In Simple mode an LLM writes
  them; in Custom mode you supply them verbatim.
- **Style of Music** is expanded into conditioning cues (genre, style)
  that steer the audio model globally.
- **Exclude** is what to leave out. Do not put negations in the Style
  box.

And the key consequence of "everything as one sound stream": there is
**no separate vocal track or instrument track inside the generator**.
Stems are a *post-generation* separation/export feature, not the
generation mechanism.

### Section tags

`[Verse]`, `[Chorus]`, `[Bridge]`, `[Outro]`, `[End]` and similar tags
are a **community convention that works in practice**. Suno has
published **no official meta-tag list** — the only labels confirmed in
a Suno release note are "Verse" and "Outro"-type labels. Elaborate tag
vocabularies (`[Genre: Rock]`, `[Texture: Tape-Saturated]`, and so on)
are community-invented and unverified.

### API character limits (v5+)

Lyrics/"prompt" 5,000 characters, style/"tags" 1,000, title 100.
These are character limits on the API, not token counts.

## Informed inference: the most likely architecture

The best-supported hypothesis for the Chirp music models (v3–v5.5) is
a **hierarchical codec language model** — the same lineage as
Bark / AudioLM / MusicLM:

> text → semantic tokens → coarse acoustic tokens → fine acoustic
> tokens → codec decoder → waveform

possibly with a diffusion or other refinement head in later versions.
Why this is the best fit: Bark is exactly this recipe; Shulman's own
"predict the next tiny little bit of audio" phrasing matches it; the
streaming/real-time constraint fits autoregressive generation; and
Extend / Replace Section behave like autoregressive continuation and
inpainting.

That is **inference, not confirmation**. No source inside Suno has
confirmed the Chirp codec, token rates, or whether v5/v6 still use
that recipe. What follows from it, also unconfirmed as mechanism:
lyrics likely act as a *sequential, content* condition (which words,
in which order, roughly when), while style acts as a *global*
condition applied across the whole generation. This matches the
product behaviour — changing one lyric changes only that line;
changing style re-rolls the whole sound — but Suno has never
confirmed the mechanism (cross-attention vs. prefix vs. embedding),
nor any text encoder.

Internal model codenames, from reverse-engineering: chirp-auk = v4.5,
chirp-bluejay = v4.5+, chirp-crow = v5, chirp-fenix = v5.5.

## Speculation: do not repeat as fact

- **A "dual transformer + diffusion" architecture for v4/v4.5.**
  Claimed only in an unattributed Scribd-hosted report and a page
  that presents invented telemetry as fact. No credible source
  confirms it. A hybrid (autoregressive planning + diffusion
  rendering) is plausible for v5/v6 — it is the direction of the
  field — but **no credible source confirms it for Suno**.
- **Most meta tags beyond core structure tags as reliable control
  tokens.** No official list exists; effects are inconsistent. They
  sometimes work because the model was trained on lyric sheets
  containing such annotations, or because the words inside the
  brackets act as ordinary text conditioning.
- **v6's architecture.** Entirely undisclosed. A diffusion/hybrid
  component cannot be ruled out, and nothing confirms it.

## What this means for prompting

This is why the toolkit is built the way it is:

- **Be specific about sound, not about process.** The model takes in
  lyrics and style cues and produces sound. Gear anchors (a real amp,
  a real mic, a real drum kit) give the style expansion something
  concrete to work with; generic adjectives give it nothing.
- **Lyrics are the most literal input you have.** Style is global
  conditioning; lyrics are sequential content conditioning. If a line
  must be sung a certain way, the direction belongs in the lyrics
  field, next to the line — not only in Style.
- **Structure tags work because the model has seen them**, not
  because Suno documents them. Keep to the core tags and put one on
  its own line.
- **Nothing here predicts how a song will sound.** The checks in this
  toolkit score rule compliance, singability, formatting, and
  songwriting conventions. Listening is the verdict.

## Timeline (capabilities only — no technical disclosure)

| Date | Release | What Suno announced |
|---|---|---|
| 1 May 2025 | v4.5 (chirp-auk) | Up to 8-min songs; 1,200+ genres; more expressive vocals; Prompt Enhancement; Covers + Personas combinable. |
| Jul 2025 | v4.5+ (chirp-bluejay) | Add Vocals, Add Instrumental, Inspire. |
| 23 Sep 2025 | v5 (chirp-crow) | Clearer audio, more natural vocals, better genre mixing, remaster with adjustable variation. Pro/Premier only at launch. |
| 25 Sep 2025 | Suno Studio | Generative audio workstation: multitrack timeline, AI-generated stems (up to 12), tempo/volume/pitch controls, audio + MIDI export. |
| 26 Mar 2026 | v5.5 (chirp-fenix) | Voices (record/upload your own singing voice), Custom Models (fine-tune on your own tracks), My Taste personalisation. |
| 9 Sep 2026 | **v6** (v6 / v6-wild / v6-mini) | Trained from scratch on different data — licensed partner data plus user preference/creation signals. Earlier models retired the same day. Plain-language editing of a single section/lyric, mashups, sampling/isolating an instrument. |
| 1 Oct 2026 | Speech (beta) | Spoken audio over original background music, generated together as one track. |

**v6 note:** "trained from scratch" is a data statement, not an
architecture statement, and it is contested — UMG/Sony's second suit
(18 Sep 2026) alleges v6 is "the fruit of the same poisoned tree"
because it was built on outputs of earlier models. No technical
disclosure accompanied any of these releases.

## Sources

- Suno's own: [Bark on GitHub](https://github.com/suno-ai/bark)
  (README, verified live 2026-11-28); [Bark model card](https://huggingface.co/suno/bark)
- CEO interviews: [Sequoia](https://sequoiacap.com/podcast/sunos-mikey-shulman-everyone-can-make-music-now)
  (verified live); [Latent Space wiki](https://latent.space/wiki/suno-a28a9d16/)
  (verified live)
- Timelines/versions: [Wikipedia — Suno](https://en.wikipedia.org/wiki/Suno);
  [TechCrunch, 9 Sep 2026](https://techcrunch.com/2026/09/09/suno-replaces-its-ai-models-with-a-new-one-trained-on-licensed-music-as-copyright-suits-pile-up/)
- General pipeline: [MuseGen explainer](https://www.musegen.ai/blog/how-does-an-ai-music-generator-work);
  [LLMBook — audio/music generation](https://llmbook.icsgen-ai.org/part-5-multimodal-llms/module-20-audio-music-generation/section-20.3.html)
- Reverse-engineering: [suno-api CLAUDE.md](https://github.com/danstoll/suno-api/blob/HEAD/CLAUDE.md)
  (codenames, API limits)
- Prompting/tags (third-party guides citing Suno help/llms.txt):
  [llms.blog](https://www.llms.blog/posts/suno-prompts-guide-templates),
  [Lumi Music](https://lumimusic.ai/blog/suno-prompts),
  [Prompt to Prompt](https://prompttoprompt.com/models/suno)

Full research report with per-source notes:
`research_notes/how-suno-turns-words-into-music-20261128-0204/report.md`
(in the toolkit author's workspace, not in this repo).

**Verification gap:** Suno's own blog/help pages could not be fetched
directly during the research (domain blocked by policy on
2026-11-28), so official wording here is cited via secondary sources
that quote or link Suno. A re-check from an unblocked fetch would
strengthen the product-level claims.
