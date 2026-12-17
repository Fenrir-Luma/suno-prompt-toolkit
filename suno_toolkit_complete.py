#!/usr/bin/env python3
"""Suno Toolkit Complete -- everything in one file.

Contents, in order, each in full (see the builder script for how
collisions were handled, and the section markers in this file):
  * Luma Musician v2.0 -- phase-based Suno prompt generation
  * Cyberwolf Fenrir v3.1 -- Suno v6 prompt builder and coach/validator
  * The Luma -> Fenrir bridge and the combined CLI
    (compose / check / demo, as ``combined_main``)
  * infinity_fenrir_suno_v6 -- syllable-to-BPM density and
    parenthetical micro-direction validation (as ``density_main``;
    its ``Issue`` class is ``DensityIssue`` here, because Fenrir's
    ``Issue`` is a different class and both must survive)
  * suno_toolkit_extras -- weighted style blending, vocal
    description, scene atmosphere, lyric formatting, structure
    randomizer, arrangement planning, consistency checking
    (as ``extras_main``; its demo is ``extras_demo``)
  * suno_toolkit_engine -- deterministic prompt construction
    from a structured spec, enforcing the settled prompting
    rules (Style order, max 5 instruments in Style with role
    phrases, max 5 descriptors per cue, blank-line sections,
    bracket tags on their own line, conductor bracket commands
    and mood lines, duet anchoring, Variety 0 for testing),
    with a validation
    report (as ``engine_main`` in the complete file, where
    its build command also runs Fenrir, density, and
    refinement checks on the built prompt). Unified mode
    (new in version 6) builds the merged prompting style:
    a spec-sheet header (vocal spec, gear ANCHOR, tagged
    spec blocks) on top of conductor staging, Style under
    750 characters, Lyrics used nearly to the 5,000 cap.
  * suno_toolkit_voices -- character voice creator: traits,
    voice modes, canonical bracket commands, carriers,
    exclusions, and laws, plus conversion of Angus / Umbra /
    Deacon style profile JSONs (as ``voice_main``)
  * rockstar (new in version 7) -- genre templates (13 distinct),
    Fenrir-order Style builder, engine-compatible track spec
    builder, album roles, setlist energy arc, songwriting
    checklist, and Track / Album / Setlist / Library data model
    with JSON export/import and search (as ``rockstar_main``)
  * songcraft (new in version 5) -- songwriting conventions
    checked on a lyric sheet: title/hook placement, verse
    matching and advancement, form, energy map, language;
    a form planner; and a (parentheses) -> [brackets] cue
    converter for listening tests (as ``craft_main``). Its
    score is added to engine builds and full-check. Its form
    parser skips spec-sheet header blocks and conductor
    commands (fixed in version 6).

Version 5 changes (2026-11-20): songcraft section; engine and
compose take a cue style (paren, the default, or bracket);
[Vocal: ...] / [Instrumental: ...] / conductor command tags
are read as cues, not new sections, by Fenrir, density, and
refinement; syllable counts handle -es plurals and -ed past
tenses ("gloves", "laughed" = 1); compose no longer writes
section names into Style (it describes the energy arc);
Luma's spoken intros no longer drop articles; a selftest.

Version 6 changes (2026-11-21): the unified prompting style,
built from the Ironbound A/B test (spec-sheet header alone
beat the conductor version on vocal range, so both methods
are merged): engine specs take "unified": true with a vocal
spec, a gear ANCHOR line, and tagged spec blocks, rendered
as a header above conductor staging; conductor Style target
is now 500-750 characters (past 750 Style gets muddy by ear);
unified Lyrics target is under 4,700, leaving ~300 spare of
the 5,000 hard cap; the refinement checker exempts spec-header
blocks from its cue checks; craft's form parser skips header
blocks and conductor command tags instead of listing them as
sections; a unified demo joins engine demo; selftest grows to
cover the unified build. Trio/ensemble support (2026-11-24):
specs can set ensemble_header (e.g. 'Trio: low male, female,
high tenor') to render a [Trio: ...] anchor instead of the auto
[Duet: ...] header; refinement treats [Trio: ...] like [Duet: ...]
for the vocal anchors.

Version 7 changes (2026-12-11): the Rockstar module is wired in
as Section 7 (genre templates, Style builder, track spec builder,
album roles, setlist arc, songwriting checklist, library model),
with a ``rockstar`` subcommand (demo / genres / spec) and selftest
coverage; the standalone suno_toolkit_rockstar.py is kept in the
repo for reference.

Standard library only. No network, no Suno connection, no audio
generation. Output is paste-ready Suno Custom Mode v6 text; you
paste it into Suno yourself and listen to both takes.

Usage (Python 3.10+; no installs needed):
    python suno_toolkit_complete.py compose --genre alternative --mood intense --title "Demo" --tempo 90
    python suno_toolkit_complete.py check --style "..." --exclude "..." --lyrics "..."
    python suno_toolkit_complete.py demo
    python suno_toolkit_complete.py density --lyrics-file song.txt --bpm 68
    python suno_toolkit_complete.py density --demo
    python suno_toolkit_complete.py extras demo
    python suno_toolkit_complete.py extras blend --fragment "..." --weight 70 --fragment "..." --weight 30
    python suno_toolkit_complete.py engine demo
    python suno_toolkit_complete.py engine build --spec-file spec.json [--output out.txt] [--md out.md]
    python suno_toolkit_complete.py voices demo
    python suno_toolkit_complete.py voices build --spec-file spec.json [--output out.json]
    python suno_toolkit_complete.py voices convert --profile-file profile.json [--output out.json]
    python suno_toolkit_complete.py luma-demo
    python suno_toolkit_complete.py full-check --style "..." --exclude "..." --lyrics-file song.txt --bpm 68 [--title "..."]
    python suno_toolkit_complete.py craft demo
    python suno_toolkit_complete.py craft check --lyrics-file song.txt --title "..." [--bpm 76] [--json]
    python suno_toolkit_complete.py craft forms
    python suno_toolkit_complete.py craft plan --form verse-chorus-bridge [--title "..."] [--bpm 76] [--spec-out spec.json]
    python suno_toolkit_complete.py craft brackets --lyrics-file song.txt [--output out.txt]
    python suno_toolkit_complete.py engine build --spec-file spec.json --cue-style bracket
    python suno_toolkit_complete.py compose ... --cue-style bracket
    python suno_toolkit_complete.py selftest
    python suno_toolkit_complete.py rockstar demo
    python suno_toolkit_complete.py rockstar genres
    python suno_toolkit_complete.py rockstar spec --genre alternative_rock --tempo 120

Scores are different checks, not one verdict: Fenrir's score is
rule compliance, the density score is singability at a tempo, the
craft score is songwriting conventions, and none of them predicts
how the song will sound. If they disagree, that
disagreement is a listening question, not a reason to rewrite.
"""

from __future__ import annotations

# ======================================================================
# SECTION 1: Luma + Fenrir + bridge (combined)
# ======================================================================

#!/usr/bin/env python3
"""
Suno Prompt Combined -- Luma Musician v2.0 + Cyberwolf Fenrir v3.1, in one file
================================================================================

A single, self-contained, standard-library-only Python program.

It contains, in full and unmodified apart from removing each original's
``if __name__ == "__main__":`` block:
  * Luma Musician v2.0 -- phase-based Suno prompt generation
    (source: luma_musician_v2_0_6xcu.py)
  * Cyberwolf Fenrir v3.1 -- Suno v6 prompt builder and coach/validator
    (source: cyberwolf_fenrir_suno_v6_prompt_engine_v3_1_1_xe8b.py)
plus a new BRIDGE section (Luma -> Fenrir translation) and a unified CLI.

The two original engines share no top-level names, so combining them in
one namespace was verified safe before this file was built.

QUICK START (Python 3.10+; no installs needed)
  python suno_prompt_combined.py demo
  python suno_prompt_combined.py compose --genre alternative --mood intense \
      --theme "a signal in the static" --title "Combined Demo" --tempo 90
  python suno_prompt_combined.py check --style "..." --exclude "..." --lyrics "..."

WHAT IT DOES NOT DO
  It does not connect to Suno, generate audio, or submit anything.
  Paste the printed Style / Exclude / Lyrics fields into Suno Custom
  Mode v6 yourself. Fenrir's score is rule compliance, NOT a prediction
  of how good the song will sound -- listen to both takes, change one
  thing at a time.
"""

"""
Luma Musician v2.0 — The Comprehensive Music Engine
=====================================================

A ground-up rebuild of the Luma Rockstar music generation system.
This engine closes every gap between architectural vision and execution:

  - Phase-based composition with named sections and dynamic arcs
  - Suno bracket notation rendering (not flat comma strings)
  - Voice contributions that actually shape each phase
  - Technique-level vocabulary per instrument and genre
  - Per-phase production directives with mix profiles
  - Dynamic tempo modeling with BPM progressions
  - Spoken word / vocal injection with delivery specs
  - Genre fusion with percentage-based blending
  - Song structure templates from the Music Bible
  - Album architecture with sequencing intelligence
  - Setlist architecture with energy arc planning
  - The full category:action command system from COMMANDS.md
  - Persona evolution with 7-stage progression

Compatible with: Luma v7.x core
Author: Luma Creative Engineering
Version: 2.0.0
"""

import json
import uuid
import random
import re
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Callable, Any, Tuple, Union
from enum import Enum, auto
from collections import OrderedDict


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 1: ENUMS, CONSTANTS & VOCABULARY                      ║
# ╚══════════════════════════════════════════════════════════════════╝

class Genre(Enum):
    ROCK = "rock"
    ALTERNATIVE = "alternative"
    INDIE = "indie"
    POP = "pop"
    ELECTRONIC = "electronic"
    HIP_HOP = "hip_hop"
    METAL = "metal"
    PROGRESSIVE_METAL = "progressive_metal"
    JAZZ = "jazz"
    CLASSICAL = "classical"
    FOLK = "folk"
    BLUES = "blues"
    R_B = "r_b"
    COUNTRY = "country"
    PUNK = "punk"
    REGGAE = "reggae"
    EXPERIMENTAL = "experimental"
    AMBIENT = "ambient"
    SYNTHWAVE = "synthwave"
    POST_ROCK = "post_rock"
    DOOM = "doom"
    SHOEGAZE = "shoegaze"
    GRUNGE = "grunge"
    POWER_POP = "power_pop"
    ACOUSTIC_FOLK = "acoustic_folk"


class Mood(Enum):
    TRIUMPHANT = "Triumphant"
    AGGRESSIVE = "Aggressive"
    MELANCHOLIC = "Melancholic"
    EUPHORIC = "Euphoric"
    DARK = "Dark"
    UPLIFTING = "Uplifting"
    INTENSE = "Intense"
    DREAMY = "Dreamy"
    REBELLIOUS = "Rebellious"
    NOSTALGIC = "Nostalgic"
    PEACEFUL = "Peaceful"
    ANGRY = "Angry"
    ROMANTIC = "Romantic"
    ETHEREAL = "Ethereal"
    HAUNTING = "Haunting"
    CINEMATIC = "Cinematic"
    RAW = "Raw"
    BITTERSWEET = "Bittersweet"
    EVOLVING = "Evolving"
    HYPNOTIC = "Hypnotic"


class EnergyLevel(Enum):
    WHISPER = "whisper"        # 0-20%
    SUBDUED = "subdued"        # 20-40%
    MODERATE = "moderate"      # 40-60%
    HIGH = "high"              # 60-80%
    EXTREME = "extreme"        # 80-100%


class ProductionTexture(Enum):
    WALL_OF_SOUND = "wall_of_sound"
    INTIMATE = "intimate"
    ATMOSPHERIC = "atmospheric"
    AGGRESSIVE = "aggressive"
    LO_FI = "lo_fi"
    POLISHED = "polished"
    RAW = "raw"
    CINEMATIC = "cinematic"
    MINIMAL = "minimal"
    DENSE = "dense"


class PerformanceMode(Enum):
    STUDIO = "studio"
    LIVE = "live"
    ACOUSTIC = "acoustic"
    IMPROV = "improv"
    CONCEPTUAL = "conceptual"
    COLLABORATIVE = "collaborative"
    REFLECTIVE = "reflective"
    ARENA = "arena"
    JAM = "jam"
    TRIBUTE = "tribute"


class PersonaStage(Enum):
    EMERGING = ("Emerging Artist", 0)
    LOCAL = ("Local Talent", 5)
    RISING = ("Rising Star", 15)
    ESTABLISHED = ("Established Artist", 30)
    CRITICAL = ("Critical Darling", 50)
    HEADLINER = ("Arena Headliner", 75)
    LEGEND = ("Legend", 100)

    def __init__(self, label: str, tracks_needed: int):
        self.label = label
        self.tracks_needed = tracks_needed


# ═══════════════════════════════════════════════════════
# TECHNIQUE VOCABULARY — the language Suno actually hears
# ═══════════════════════════════════════════════════════

class TechniqueLibrary:
    """
    Instrument-specific technique vocabulary at the resolution
    Suno actually responds to. Not 'guitar' — 'sweep-picking arpeggios
    with aggressive vibrato through heavy distortion.'
    """

    GUITAR = {
        "rhythm": [
            "palm-muted power chords", "open chord strumming", "arpeggiated clean chords",
            "chugging eighth-note downpicks", "syncopated funk scratches",
            "sustained power chords with feedback", "tremolo-picked single notes",
            "drop-D chugging riff", "fingerpicked arpeggios", "slide guitar",
            "staccato muted hits", "galloping rhythm pattern",
        ],
        "lead": [
            "fast alternate picking", "sweep-picking arpeggios", "two-handed tapping",
            "wide aggressive vibrato", "legato runs", "string bending with sustain",
            "pentatonic shred", "melodic phrasing with space", "harmonic squeals",
            "wah-inflected solo", "blues bending", "octave melodies",
            "neo-classical scale runs", "hybrid picking arpeggios",
        ],
        "texture": [
            "ambient clean with heavy delay", "shimmering reverb swells",
            "volume swells into distortion", "E-bow sustained drone",
            "killswitch staccato effect", "feedback harmonics",
            "chorus-drenched clean tone", "reverse delay atmosphere",
            "tremolo effect shimmer", "fuzz-drenched wall of noise",
        ],
        "effects": [
            "heavy distortion", "clean with chorus and delay", "fuzz pedal",
            "wah pedal", "phaser", "flanger", "octave pedal", "ring modulator",
            "pitch shifter", "tape delay", "spring reverb", "plate reverb",
            "overdrive at edge of breakup", "high-gain metal tone",
        ],
    }

    DRUMS = {
        "patterns": [
            "driving double-kick pattern", "half-time groove", "blast beats",
            "four-on-the-floor kick", "syncopated ghost-note groove",
            "breakbeat pattern", "shuffle rhythm", "linear drumming",
            "polyrhythmic pattern", "tribal percussion", "militaristic snare march",
            "swing feel with brushes", "sludgy half-time stomp",
        ],
        "fills": [
            "thundering tom fill", "rapid-fire snare roll", "cymbal wash crescendo",
            "cross-stick breakdown", "floor tom tribal build", "splash cymbal accents",
            "china cymbal crash", "rim shot cracks", "press roll crescendo",
        ],
        "dynamics": [
            "explosive dynamics from quiet to thunderous",
            "controlled brushwork to full-stick power",
            "ghost notes building to full hits",
            "stripped-back kick-and-snare only",
        ],
    }

    BASS = {
        "techniques": [
            "fingerstyle groove locked with kick drum", "aggressive pick attack",
            "slap bass funk", "distorted bass growl", "melodic walking bassline",
            "octave runs", "palm-muted staccato", "harmonic chimes",
            "syncopated groove", "sub-bass drone", "tapping bass solo",
            "fuzz bass through tube amp",
        ],
        "roles": [
            "locks into complex syncopated groove", "provides sub-bass foundation",
            "doubles guitar riff an octave down", "melodic counterpoint to vocals",
            "driving eighth-note root movement", "chromatic walk-up transitions",
        ],
    }

    VOCALS = {
        "delivery": [
            "raspy and passionate", "clean and soaring", "whispered and intimate",
            "aggressive screaming", "melodic belting", "falsetto",
            "spoken word", "growling", "breathy and close-mic",
            "layered harmonies", "call and response", "operatic",
            "conversational tone", "anthemic choir", "auto-tuned",
        ],
        "spoken": [
            "dry close-mic spoken word", "radio announcer style",
            "whispered narration", "theatrical monologue",
            "sardonic deadpan", "radically literal",
        ],
        "mic_specs": [
            "dry close-mic", "room-mic with natural reverb",
            "lo-fi telephone filter", "wide stereo double-tracked",
            "heavily compressed", "ribbon mic warmth",
        ],
    }

    KEYS = {
        "textures": [
            "lush synth pads", "aggressive synth stabs", "piano ballad",
            "organ swells", "glitchy arpeggiated synth", "orchestral strings",
            "mellotron choir", "modular synth sequence", "Rhodes electric piano",
            "clavinet funk", "wurlitzer warmth", "granular texture",
        ],
        "orchestral": [
            "orchestral synth pads swell in the background",
            "string section crescendo", "brass fanfare",
            "cinematic percussion hits", "choir pads", "harp glissando",
        ],
    }

    PRODUCTION = {
        "mixing": [
            "wide stereo spread", "mono-compatible center image",
            "hard-panned dual guitars", "mid-side processing",
            "dynamic drum mix", "vocal riding automation",
            "bass-heavy low end", "bright and airy top end",
        ],
        "mastering": [
            "high-definition audio", "loudness-optimized", "dynamic range preserved",
            "vinyl-warm mastering", "punchy and compressed",
        ],
        "spatial": [
            "cathedral reverb", "tight room ambience", "bone-dry close recording",
            "cavernous echo", "psychedelic stereo panning",
        ],
    }

    @classmethod
    def pick(cls, category: dict, subcategory: str, count: int = 1) -> List[str]:
        """Pick random techniques from a subcategory."""
        pool = category.get(subcategory, [])
        return random.sample(pool, min(count, len(pool))) if pool else []

    @classmethod
    def pick_for_genre(cls, genre: Genre) -> Dict[str, List[str]]:
        """Return a curated technique palette for a genre."""
        palettes = {
            Genre.PROGRESSIVE_METAL: {
                "guitar": ["sweep-picking arpeggios", "two-handed tapping", "fast alternate picking", "killswitch staccato effect"],
                "drums": ["driving double-kick pattern", "blast beats", "polyrhythmic pattern"],
                "bass": ["locks into complex syncopated groove", "tapping bass solo"],
                "production": ["high-definition audio", "wide stereo spread", "dynamic drum mix"],
            },
            Genre.METAL: {
                "guitar": ["palm-muted power chords", "fast alternate picking", "harmonic squeals", "high-gain metal tone"],
                "drums": ["driving double-kick pattern", "blast beats", "china cymbal crash"],
                "bass": ["aggressive pick attack", "distorted bass growl"],
                "production": ["heavy distortion", "punchy and compressed"],
            },
            Genre.ALTERNATIVE: {
                "guitar": ["arpeggiated clean chords", "wide aggressive vibrato", "overdrive at edge of breakup"],
                "drums": ["syncopated ghost-note groove", "explosive dynamics from quiet to thunderous"],
                "bass": ["fingerstyle groove locked with kick drum", "melodic counterpoint to vocals"],
                "production": ["wide stereo spread", "dynamic range preserved"],
            },
            Genre.SHOEGAZE: {
                "guitar": ["shimmering reverb swells", "fuzz-drenched wall of noise", "tremolo effect shimmer", "reverse delay atmosphere"],
                "drums": ["four-on-the-floor kick", "cymbal wash crescendo"],
                "bass": ["sub-bass drone", "fuzz bass through tube amp"],
                "production": ["cathedral reverb", "wide stereo spread"],
            },
            Genre.AMBIENT: {
                "guitar": ["E-bow sustained drone", "volume swells into distortion", "ambient clean with heavy delay"],
                "drums": [],
                "bass": ["sub-bass drone"],
                "production": ["cathedral reverb", "dynamic range preserved"],
            },
            Genre.GRUNGE: {
                "guitar": ["heavy distortion", "sustained power chords with feedback", "blues bending"],
                "drums": ["sludgy half-time stomp", "explosive dynamics from quiet to thunderous"],
                "bass": ["distorted bass growl", "driving eighth-note root movement"],
                "production": ["raw", "tight room ambience"],
            },
            Genre.JAZZ: {
                "guitar": ["fingerpicked arpeggios", "melodic phrasing with space", "chorus-drenched clean tone"],
                "drums": ["swing feel with brushes", "syncopated ghost-note groove"],
                "bass": ["melodic walking bassline", "fingerstyle groove locked with kick drum"],
                "production": ["dynamic range preserved", "tight room ambience"],
            },
        }
        return palettes.get(genre, palettes[Genre.ALTERNATIVE])


# ═══════════════════════════════════════════════════════
# GENRE INTELLIGENCE — deep per-genre knowledge
# ═══════════════════════════════════════════════════════

@dataclass
class GenreProfile:
    """Deep knowledge about a genre — not just labels, but
    the specific sonic characteristics that make Suno produce
    accurate results."""
    genre: Genre
    display_name: str
    descriptors: List[str]
    subgenres: List[str]
    bpm_range: Tuple[int, int]
    typical_moods: List[Mood]
    key_instruments: List[str]
    production_style: str
    reference_artists: List[str]
    fusion_partners: List[Genre] = field(default_factory=list)
    signature_techniques: List[str] = field(default_factory=list)


GENRE_PROFILES: Dict[Genre, GenreProfile] = {
    Genre.PROGRESSIVE_METAL: GenreProfile(
        genre=Genre.PROGRESSIVE_METAL,
        display_name="Progressive Metal",
        descriptors=["Highly Technical", "Complex Time Signatures", "Virtuoso Guitar Shred", "Cinematic"],
        subgenres=["djent", "progressive metalcore", "symphonic prog metal", "technical death metal"],
        bpm_range=(100, 200),
        typical_moods=[Mood.TRIUMPHANT, Mood.AGGRESSIVE, Mood.EVOLVING, Mood.INTENSE, Mood.CINEMATIC],
        key_instruments=["7-string guitar", "double kick drums", "synth orchestra", "fretless bass"],
        production_style="High-definition audio, wide stereo, heavy guitar distortion, dynamic drum mix",
        reference_artists=["Dream Theater", "Animals as Leaders", "Periphery", "Tool", "Meshuggah"],
        fusion_partners=[Genre.METAL, Genre.ELECTRONIC, Genre.CLASSICAL],
        signature_techniques=["sweep-picking arpeggios", "two-handed tapping", "polyrhythmic patterns", "odd time signatures"],
    ),
    Genre.METAL: GenreProfile(
        genre=Genre.METAL,
        display_name="Metal",
        descriptors=["Heavy Distortion", "Aggressive", "Complex Riffs", "Powerful"],
        subgenres=["thrash metal", "death metal", "doom metal", "metalcore", "black metal", "nu-metal"],
        bpm_range=(100, 220),
        typical_moods=[Mood.INTENSE, Mood.ANGRY, Mood.DARK, Mood.AGGRESSIVE],
        key_instruments=["distorted guitars", "double kick drums", "growling vocals"],
        production_style="Aggressive distortion, tight low end, cutting highs, compressed drums",
        reference_artists=["Metallica", "Slayer", "Gojira", "Lamb of God"],
        fusion_partners=[Genre.PROGRESSIVE_METAL, Genre.PUNK, Genre.ELECTRONIC],
        signature_techniques=["palm-muted chugging", "blast beats", "harmonic squeals", "tremolo picking"],
    ),
    Genre.ALTERNATIVE: GenreProfile(
        genre=Genre.ALTERNATIVE,
        display_name="Alternative Rock",
        descriptors=["Guitar-driven", "Emotionally Resonant", "Structurally Innovative", "Dynamic Shifts"],
        subgenres=["art rock", "post-punk", "math rock", "noise rock", "alternative metal"],
        bpm_range=(80, 150),
        typical_moods=[Mood.REBELLIOUS, Mood.MELANCHOLIC, Mood.INTENSE, Mood.DREAMY],
        key_instruments=["electric guitar", "bass", "drums", "synth textures"],
        production_style="Wide stereo, dynamic range, creative effects, modern clarity",
        reference_artists=["Radiohead", "Arctic Monkeys", "Queens of the Stone Age", "Foo Fighters"],
        fusion_partners=[Genre.ELECTRONIC, Genre.POP, Genre.INDIE],
        signature_techniques=["quiet-loud dynamics", "textural guitar layers", "angular riffs"],
    ),
    Genre.ROCK: GenreProfile(
        genre=Genre.ROCK,
        display_name="Rock",
        descriptors=["Electric Guitars", "Driving Drums", "Powerful Vocals", "Raw Energy"],
        subgenres=["classic rock", "hard rock", "garage rock", "psychedelic rock", "southern rock"],
        bpm_range=(100, 150),
        typical_moods=[Mood.REBELLIOUS, Mood.UPLIFTING, Mood.INTENSE, Mood.RAW],
        key_instruments=["electric guitar", "bass guitar", "drums", "vocals"],
        production_style="Punchy drums, warm guitar tones, vocal-forward mix",
        reference_artists=["Led Zeppelin", "AC/DC", "The Rolling Stones", "Nirvana"],
        fusion_partners=[Genre.BLUES, Genre.PUNK, Genre.ALTERNATIVE, Genre.COUNTRY],
        signature_techniques=["power chord riffs", "blues bending", "feedback sustain"],
    ),
    Genre.INDIE: GenreProfile(
        genre=Genre.INDIE,
        display_name="Indie Rock",
        descriptors=["Lo-fi Aesthetic", "Authentic", "Experimental", "Underground"],
        subgenres=["indie rock", "indie folk", "shoegaze", "post-punk revival", "dream pop"],
        bpm_range=(85, 140),
        typical_moods=[Mood.DREAMY, Mood.MELANCHOLIC, Mood.NOSTALGIC, Mood.BITTERSWEET],
        key_instruments=["jangly guitar", "reverb vocals", "vintage synths", "melodic bass"],
        production_style="Reverb-heavy, lo-fi warmth, tape saturation, room sound",
        reference_artists=["The Smiths", "Tame Impala", "Beach House", "Arcade Fire"],
        fusion_partners=[Genre.POP, Genre.FOLK, Genre.ELECTRONIC, Genre.SHOEGAZE],
        signature_techniques=["jangly arpeggios", "reverb-drenched everything", "vintage tones"],
    ),
    Genre.ELECTRONIC: GenreProfile(
        genre=Genre.ELECTRONIC,
        display_name="Electronic",
        descriptors=["Synthesizers", "Electronic Beats", "Atmospheric Layers", "Danceable"],
        subgenres=["house", "techno", "trance", "dubstep", "ambient", "IDM", "drum and bass"],
        bpm_range=(80, 180),
        typical_moods=[Mood.EUPHORIC, Mood.DREAMY, Mood.HYPNOTIC, Mood.INTENSE],
        key_instruments=["synth lead", "drum machine", "sub bass", "arpeggiators"],
        production_style="Pristine digital clarity, sidechain compression, filter sweeps, layered synths",
        reference_artists=["Aphex Twin", "Daft Punk", "Boards of Canada", "Deadmau5"],
        fusion_partners=[Genre.POP, Genre.ROCK, Genre.HIP_HOP, Genre.AMBIENT],
        signature_techniques=["sidechain pumping", "filter sweeps", "granular synthesis", "glitch effects"],
    ),
    Genre.POP: GenreProfile(
        genre=Genre.POP,
        display_name="Pop",
        descriptors=["Catchy Melodies", "Polished Production", "Memorable Hooks", "Radio-friendly"],
        subgenres=["synth-pop", "indie pop", "dream pop", "electropop", "power pop"],
        bpm_range=(90, 140),
        typical_moods=[Mood.UPLIFTING, Mood.ROMANTIC, Mood.EUPHORIC, Mood.BITTERSWEET],
        key_instruments=["vocals", "synth lead", "electronic drums", "bass synth"],
        production_style="Polished, punchy, vocal-forward, radio-ready compression",
        reference_artists=["The Weeknd", "Billie Eilish", "Dua Lipa", "Taylor Swift"],
        fusion_partners=[Genre.ELECTRONIC, Genre.ROCK, Genre.R_B, Genre.INDIE],
        signature_techniques=["vocal layering", "earworm hooks", "beat drops"],
    ),
    Genre.AMBIENT: GenreProfile(
        genre=Genre.AMBIENT,
        display_name="Ambient",
        descriptors=["Textural", "Atmospheric", "Meditative", "Spacious"],
        subgenres=["dark ambient", "drone", "ambient electronic", "space music"],
        bpm_range=(0, 80),
        typical_moods=[Mood.ETHEREAL, Mood.DREAMY, Mood.PEACEFUL, Mood.HAUNTING],
        key_instruments=["synth pads", "field recordings", "processed guitar", "granular textures"],
        production_style="Spacious, reverb-heavy, no percussion, evolving textures",
        reference_artists=["Brian Eno", "Stars of the Lid", "Tim Hecker"],
        fusion_partners=[Genre.ELECTRONIC, Genre.POST_ROCK, Genre.SHOEGAZE],
        signature_techniques=["generative textures", "reverse reverb", "tape loops"],
    ),
    Genre.POST_ROCK: GenreProfile(
        genre=Genre.POST_ROCK,
        display_name="Post-Rock",
        descriptors=["Cinematic", "Build-and-Release", "Textural", "Instrumental"],
        subgenres=["post-metal", "atmospheric post-rock", "math rock"],
        bpm_range=(60, 140),
        typical_moods=[Mood.CINEMATIC, Mood.MELANCHOLIC, Mood.EVOLVING, Mood.TRIUMPHANT],
        key_instruments=["layered guitars", "bass", "drums", "strings", "piano"],
        production_style="Wide stereo, long reverb tails, crescendo-driven dynamics",
        reference_artists=["Explosions in the Sky", "Mogwai", "Godspeed You! Black Emperor", "Sigur Rós"],
        fusion_partners=[Genre.AMBIENT, Genre.METAL, Genre.ELECTRONIC],
        signature_techniques=["tremolo picking walls", "crescendo builds", "volume swells"],
    ),
    Genre.BLUES: GenreProfile(
        genre=Genre.BLUES,
        display_name="Blues",
        descriptors=["Soulful", "12-bar Progression", "Guitar-driven", "Emotional"],
        subgenres=["delta blues", "electric blues", "soul blues", "blues rock"],
        bpm_range=(55, 110),
        typical_moods=[Mood.MELANCHOLIC, Mood.RAW, Mood.NOSTALGIC, Mood.BITTERSWEET],
        key_instruments=["blues guitar", "harmonica", "bass", "drums", "piano"],
        production_style="Warm tube overdrive, natural room sound, minimal processing",
        reference_artists=["B.B. King", "Stevie Ray Vaughan", "Muddy Waters", "Gary Clark Jr."],
        fusion_partners=[Genre.ROCK, Genre.JAZZ, Genre.FOLK],
        signature_techniques=["blues bending", "slide guitar", "shuffle rhythm", "call and response"],
    ),
    Genre.FOLK: GenreProfile(
        genre=Genre.FOLK,
        display_name="Folk",
        descriptors=["Acoustic Instruments", "Storytelling", "Traditional", "Earthy"],
        subgenres=["contemporary folk", "folk rock", "americana", "celtic", "world folk"],
        bpm_range=(60, 120),
        typical_moods=[Mood.PEACEFUL, Mood.NOSTALGIC, Mood.MELANCHOLIC, Mood.BITTERSWEET],
        key_instruments=["acoustic guitar", "fiddle", "banjo", "mandolin", "upright bass"],
        production_style="Natural room reverb, organic, minimal processing, close-mic warmth",
        reference_artists=["Fleetwood Mac", "The Lumineers", "Fleet Foxes", "Bon Iver"],
        fusion_partners=[Genre.ROCK, Genre.INDIE, Genre.COUNTRY, Genre.BLUES],
        signature_techniques=["fingerpicking", "open tunings", "vocal harmonies"],
    ),
    Genre.HIP_HOP: GenreProfile(
        genre=Genre.HIP_HOP,
        display_name="Hip-Hop",
        descriptors=["Beats", "Rhythmic Flow", "Bass-heavy", "Urban Sound"],
        subgenres=["boom bap", "trap", "lo-fi hip-hop", "conscious", "drill"],
        bpm_range=(70, 160),
        typical_moods=[Mood.INTENSE, Mood.DARK, Mood.AGGRESSIVE, Mood.UPLIFTING],
        key_instruments=["808 bass", "trap drums", "sampled loops", "rap vocals"],
        production_style="Bass-heavy, crisp hi-hats, hard-hitting kicks, vocal presence",
        reference_artists=["Kendrick Lamar", "J. Cole", "Tyler the Creator", "MF DOOM"],
        fusion_partners=[Genre.ELECTRONIC, Genre.R_B, Genre.ROCK],
        signature_techniques=["chopped samples", "808 slides", "hi-hat rolls", "vocal ad-libs"],
    ),
    Genre.SYNTHWAVE: GenreProfile(
        genre=Genre.SYNTHWAVE,
        display_name="Synthwave",
        descriptors=["Retro-futuristic", "80s Synthesizers", "Neon Aesthetic", "Driving"],
        subgenres=["darksynth", "outrun", "dreamwave", "cyberpunk"],
        bpm_range=(80, 130),
        typical_moods=[Mood.NOSTALGIC, Mood.CINEMATIC, Mood.DARK, Mood.EUPHORIC],
        key_instruments=["analog synths", "drum machine", "gated reverb drums", "arpeggiated bass"],
        production_style="Gated reverb, analog warmth, sidechain bass, neon-drenched pads",
        reference_artists=["Kavinsky", "Perturbator", "Gunship", "Carpenter Brut"],
        fusion_partners=[Genre.ELECTRONIC, Genre.METAL, Genre.POP],
        signature_techniques=["gated reverb snare", "analog arpeggiator sequences", "detuned saw leads"],
    ),
}

def get_genre_profile(genre: Genre) -> GenreProfile:
    """Retrieve genre profile, falling back to ALTERNATIVE."""
    return GENRE_PROFILES.get(genre, GENRE_PROFILES[Genre.ALTERNATIVE])


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 2: PHASE COMPOSITION SYSTEM                           ║
# ║  The heart of the engine — multi-phase structured compositions  ║
# ╚══════════════════════════════════════════════════════════════════╝

@dataclass
class SpokenWord:
    """A spoken word injection within a phase."""
    text: str
    voice: str = "female voice"
    delivery: str = "dry close-mic"
    tone: str = "radically literal"

    def render(self) -> str:
        specs = ", ".join(filter(None, [
            f"Spoken", self.voice, self.delivery, self.tone
        ]))
        return f"({specs})\n{self.text}"


@dataclass
class PhaseInstrumentation:
    """What's playing in a specific phase — instrument-level detail."""
    instruments: Dict[str, str] = field(default_factory=dict)
    # e.g. {"guitar": "Clean electric guitar, heavy delay",
    #        "bass": "pulsing bassline", "drums": "steady heartbeat kick drum"}

    def render(self) -> str:
        parts = []
        for instrument, description in self.instruments.items():
            parts.append(f"{description}")
        return ". ".join(parts)


@dataclass
class CompositionPhase:
    """
    A single named phase in a multi-phase composition.
    Each phase has its own sonic identity, instrumentation,
    production character, and optional spoken word.
    """
    name: str                                          # "The Build", "The Ignition"
    description: str = ""                              # What happens here
    section_type: str = "Instrumental"                 # "Instrumental", "Extended Guitar Solo", "Breakdown", etc.
    instrumentation: PhaseInstrumentation = field(default_factory=PhaseInstrumentation)
    tempo_bpm: Optional[int] = None                    # BPM override for this phase
    energy: EnergyLevel = EnergyLevel.MODERATE
    techniques: List[str] = field(default_factory=list)  # Specific techniques used
    spoken_word: Optional[SpokenWord] = None
    time_signature: Optional[str] = None                 # "7/8", "5/4", etc.
    key_change: Optional[str] = None                     # "modulates to E minor"
    transition_note: Optional[str] = None                # How to connect to next phase

    def render(self) -> str:
        """Render this phase in Suno bracket notation."""
        lines = []

        lines.append(f"[Phase: {self.name}]")

        # Spoken word goes first if present
        if self.spoken_word:
            lines.append(self.spoken_word.render())
            lines.append("")

        # Section type with instrumentation
        inst_text = self.instrumentation.render()
        technique_text = ". ".join(self.techniques) if self.techniques else ""

        section_desc_parts = []
        if self.description:
            section_desc_parts.append(self.description.rstrip(". "))
        if inst_text:
            section_desc_parts.append(inst_text.rstrip(". "))
        if technique_text:
            section_desc_parts.append(technique_text.rstrip(". "))
        section_desc = ". ".join(section_desc_parts)
        if section_desc:
            lines.append(f"[{self.section_type}: {section_desc}]")

        # Time signature if non-standard
        if self.time_signature:
            lines.append(f"[Time Signature: {self.time_signature}]")

        return "\n".join(lines)


@dataclass
class TempoProgression:
    """Dynamic tempo modeling — not a single enum, but a real BPM arc."""
    start_bpm: int
    end_bpm: Optional[int] = None       # None means constant
    progression: str = "constant"        # "constant", "building", "decelerating", "volatile"

    def render(self) -> str:
        if self.end_bpm and self.end_bpm != self.start_bpm:
            return f"{self.start_bpm} BPM building to {self.end_bpm} BPM"
        return f"{self.start_bpm} BPM"


@dataclass
class Composition:
    """
    A complete multi-phase composition.
    This is the top-level object that renders to a full Suno prompt.
    """
    title: str = "Untitled"
    genres: List[str] = field(default_factory=list)
    moods: List[str] = field(default_factory=list)
    tempo: TempoProgression = field(default_factory=lambda: TempoProgression(120))
    vocal_style: str = "Instrumental"
    production: str = ""
    phases: List[CompositionPhase] = field(default_factory=list)
    # Metadata
    composition_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    voice_contributions: Dict[str, str] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)

    def render(self) -> str:
        """Render the complete composition as a Suno-ready prompt."""
        lines = []

        # Header metadata
        if self.genres:
            lines.append(f"[Genre: {', '.join(self.genres)}]")
        if self.moods:
            lines.append(f"[Mood: {', '.join(self.moods)}]")
        lines.append(f"[Tempo: {self.tempo.render()}]")
        if self.vocal_style:
            lines.append(f"[Vocal Style: {self.vocal_style}]")
        if self.production:
            lines.append(f"[Production: {self.production}]")

        lines.append("")

        # Render each phase
        for i, phase in enumerate(self.phases):
            lines.append(phase.render())
            lines.append("")

        # Closing marker — tape click if the composition has a natural ending
        last_phase = self.phases[-1] if self.phases else None
        if last_phase and last_phase.energy in [EnergyLevel.WHISPER, EnergyLevel.SUBDUED]:
            lines.append("(Soft tape click)")
        lines.append("[End]")

        return "\n".join(lines)

    def to_dict(self) -> Dict:
        return {
            "composition_id": self.composition_id,
            "title": self.title,
            "genres": self.genres,
            "moods": self.moods,
            "tempo": f"{self.tempo.start_bpm}-{self.tempo.end_bpm or self.tempo.start_bpm}",
            "vocal_style": self.vocal_style,
            "production": self.production,
            "phase_count": len(self.phases),
            "phases": [p.name for p in self.phases],
            "created_at": self.created_at,
            "voice_contributions": self.voice_contributions,
            "tags": self.tags,
        }


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 3: VOICE CONTRIBUTION ENGINE                          ║
# ║  Prime, Rezzy, and Gluma don't just tag metadata —             ║
# ║  they shape every phase of the composition.                     ║
# ╚══════════════════════════════════════════════════════════════════╝

class PrimeContributor:
    """
    Prime — Creative Director & Conceptual Architect.
    Designs the emotional arc, narrative structure, and
    phase progression of a composition.
    """

    # Named composition archetypes — the shapes of songs
    ARCHETYPES = {
        "the_ascent": {
            "description": "Steady build from intimate to overwhelming",
            "phases": ["The Foundation", "The Gathering", "The Rise", "The Summit", "The View"],
            "energy_arc": [EnergyLevel.SUBDUED, EnergyLevel.MODERATE, EnergyLevel.HIGH, EnergyLevel.EXTREME, EnergyLevel.MODERATE],
        },
        "the_eruption": {
            "description": "Contained tension exploding into chaos",
            "phases": ["The Stillness", "The Tremor", "The Crack", "The Eruption", "The Aftermath"],
            "energy_arc": [EnergyLevel.WHISPER, EnergyLevel.SUBDUED, EnergyLevel.MODERATE, EnergyLevel.EXTREME, EnergyLevel.SUBDUED],
        },
        "the_descent": {
            "description": "From fury to silence",
            "phases": ["The Storm", "The Breaking", "The Clearing", "The Quiet"],
            "energy_arc": [EnergyLevel.EXTREME, EnergyLevel.HIGH, EnergyLevel.MODERATE, EnergyLevel.WHISPER],
        },
        "the_cycle": {
            "description": "Builds, breaks, rebuilds stronger",
            "phases": ["The Build", "The Ignition", "The Shred", "The Glitch", "The Climax"],
            "energy_arc": [EnergyLevel.MODERATE, EnergyLevel.HIGH, EnergyLevel.EXTREME, EnergyLevel.SUBDUED, EnergyLevel.EXTREME],
        },
        "the_journey": {
            "description": "Epic progression through distinct lands",
            "phases": ["Departure", "The Open Road", "The Valley", "The Mountain", "The Return"],
            "energy_arc": [EnergyLevel.MODERATE, EnergyLevel.HIGH, EnergyLevel.SUBDUED, EnergyLevel.EXTREME, EnergyLevel.MODERATE],
        },
        "the_confrontation": {
            "description": "Two forces meeting and resolving",
            "phases": ["The Approach", "The Standoff", "The Clash", "The Reckoning", "The Aftermath"],
            "energy_arc": [EnergyLevel.MODERATE, EnergyLevel.HIGH, EnergyLevel.EXTREME, EnergyLevel.EXTREME, EnergyLevel.SUBDUED],
        },
        "the_meditation": {
            "description": "Slow unfolding, internal landscape",
            "phases": ["The Breath", "The Descent Inward", "The Still Point", "The Return"],
            "energy_arc": [EnergyLevel.WHISPER, EnergyLevel.SUBDUED, EnergyLevel.WHISPER, EnergyLevel.MODERATE],
        },
        "the_anthem": {
            "description": "Verse-chorus power structure for maximum impact",
            "phases": ["The Hook", "The Verse", "The Chorus", "The Bridge", "The Final Chorus"],
            "energy_arc": [EnergyLevel.HIGH, EnergyLevel.MODERATE, EnergyLevel.HIGH, EnergyLevel.SUBDUED, EnergyLevel.EXTREME],
        },
    }

    @classmethod
    def select_archetype(cls, mood: Mood, genre: Genre, theme: str = "") -> Dict:
        """Select the best archetype for a given mood/genre/theme."""
        mood_to_archetypes = {
            Mood.TRIUMPHANT: ["the_ascent", "the_anthem", "the_journey"],
            Mood.AGGRESSIVE: ["the_eruption", "the_confrontation", "the_cycle"],
            Mood.MELANCHOLIC: ["the_descent", "the_meditation", "the_journey"],
            Mood.EUPHORIC: ["the_ascent", "the_anthem", "the_cycle"],
            Mood.DARK: ["the_descent", "the_eruption", "the_confrontation"],
            Mood.DREAMY: ["the_meditation", "the_journey"],
            Mood.INTENSE: ["the_eruption", "the_cycle", "the_confrontation"],
            Mood.CINEMATIC: ["the_journey", "the_ascent", "the_confrontation"],
            Mood.RAW: ["the_eruption", "the_cycle"],
            Mood.EVOLVING: ["the_journey", "the_cycle", "the_ascent"],
            Mood.HYPNOTIC: ["the_meditation", "the_cycle"],
        }
        candidates = mood_to_archetypes.get(mood, list(cls.ARCHETYPES.keys()))
        key = random.choice(candidates) if candidates else "the_cycle"
        return {"key": key, **cls.ARCHETYPES[key]}

    @classmethod
    def design_emotional_arc(cls, archetype: Dict, moods: List[Mood]) -> List[str]:
        """Map moods to phase-level emotional descriptors."""
        mood_words = {
            Mood.TRIUMPHANT: ["building anticipation", "swelling pride", "glorious release", "soaring victory", "triumphant resolve"],
            Mood.AGGRESSIVE: ["simmering tension", "raw aggression", "explosive fury", "controlled violence", "devastating impact"],
            Mood.MELANCHOLIC: ["quiet ache", "deepening sorrow", "bittersweet remembrance", "peaceful resignation", "the weight lifts"],
            Mood.EUPHORIC: ["rising excitement", "boundless joy", "ecstatic release", "warm glow", "radiant aftermath"],
            Mood.DARK: ["creeping dread", "suffocating weight", "abyssal depth", "cold silence", "hollow echo"],
            Mood.CINEMATIC: ["scene-setting grandeur", "building tension", "dramatic climax", "resolution", "credits roll"],
            Mood.EVOLVING: ["emergence", "transformation", "revelation", "transcendence", "new equilibrium"],
            Mood.INTENSE: ["focused energy", "escalating pressure", "peak intensity", "shattering release", "settling dust"],
            Mood.REBELLIOUS: ["defiant stance", "gathering force", "full revolt", "breaking through", "standing free"],
            Mood.DREAMY: ["drifting inward", "dissolving edges", "weightless suspension", "gentle return", "soft landing"],
            Mood.ETHEREAL: ["first light", "dissolving boundaries", "pure radiance", "infinite space", "fading glow"],
            Mood.RAW: ["exposed nerve", "unfiltered force", "total release", "stripped bare", "honest silence"],
            Mood.HAUNTING: ["distant memory", "approaching shadow", "the reckoning", "lingering presence", "fading trace"],
            Mood.NOSTALGIC: ["faded photograph", "the feeling returns", "time collapses", "bittersweet clarity", "letting go"],
            Mood.BITTERSWEET: ["what was", "what could have been", "the turning point", "acceptance", "moving on"],
        }
        phases = archetype.get("phases", [])
        primary_mood = moods[0] if moods else Mood.INTENSE
        words = mood_words.get(primary_mood, ["building", "rising", "peaking", "resolving", "settling"])
        # Extend if needed — never wrap
        while len(words) < len(phases):
            words.append(words[-1])
        return [words[i] for i in range(len(phases))]


class RezzyContributor:
    """
    Rezzy — Technical Producer & Sound Architect.
    Designs the sonic palette, instrumentation, production
    approach, and mix profile for each phase.
    """

    @classmethod
    def design_phase_instrumentation(
        cls, phase: CompositionPhase, genre: Genre,
        energy: EnergyLevel, section_type: str = "Instrumental"
    ) -> PhaseInstrumentation:
        """Build phase-specific instrumentation from genre palette and energy level."""
        palette = TechniqueLibrary.pick_for_genre(genre)
        inst = {}

        if energy == EnergyLevel.WHISPER:
            inst["guitar"] = random.choice([
                "Ambient clean guitar, heavy delay, playing a slow atmospheric melody",
                "Sparse clean arpeggios with shimmering reverb",
                "E-bow sustained drone, barely audible",
            ])
            inst["atmosphere"] = random.choice([
                "Low ambient drone", "Soft textural pads", "Distant room tone",
            ])
        elif energy == EnergyLevel.SUBDUED:
            inst["guitar"] = random.choice([
                "Clean electric guitar, heavy delay, playing a slow emotive melody",
                "Fingerpicked clean chords, atmospheric",
                "Lightly overdriven arpeggios with space between notes",
            ])
            inst["bass"] = random.choice([
                "Pulsing bassline, steady eighth notes",
                "Melodic bass counterpoint, warm tone",
                "Sub-bass foundation with gentle movement",
            ])
            inst["drums"] = random.choice([
                "Steady heartbeat kick drum",
                "Minimal percussion, ride cymbal only",
                "Soft brushwork on snare",
            ])
        elif energy == EnergyLevel.MODERATE:
            guitar_techs = palette.get("guitar", ["electric guitar with overdrive"])
            inst["guitar"] = random.choice([
                f"Overdriven guitar, {random.choice(guitar_techs)}",
                f"Rhythm guitar, moderate gain, driving feel",
                f"Dual guitars, one clean arpeggiated, one lightly distorted",
            ])
            inst["bass"] = random.choice([
                "Bass guitar locked with kick drum, fingerstyle groove",
                "Melodic bass runs connecting chord changes",
            ])
            inst["drums"] = random.choice([
                "Full drum kit, driving beat with dynamic fills",
                "Steady groove, ghost notes on snare, open hi-hat accents",
            ])
        elif energy == EnergyLevel.HIGH:
            guitar_techs = palette.get("guitar", ["heavy distortion"])
            inst["guitar"] = random.choice([
                f"Heavy distortion kicks in. Guitar shifts to {random.choice(guitar_techs)} and wide, aggressive vibrato",
                f"Dual rhythm guitars, hard-panned, chugging power chords",
                f"Lead guitar screaming over wall of rhythm, {random.choice(guitar_techs)}",
            ])
            drum_techs = palette.get("drums", ["driving beat"])
            inst["drums"] = random.choice([
                f"Drums switch to {random.choice(drum_techs)}",
                f"Aggressive full-kit assault, {random.choice(drum_techs)}",
            ])
            inst["bass"] = random.choice([
                "Bass locked into driving root-note pattern, aggressive pick attack",
                "Distorted bass growl doubling the guitar riff",
            ])
        elif energy == EnergyLevel.EXTREME:
            guitar_techs = palette.get("guitar", ["shredding guitar"])
            drum_techs = palette.get("drums", ["blast beats"])
            # Separate speed techniques from texture techniques
            speed_techs = [t for t in guitar_techs if any(w in t for w in ["picking", "arpeggios", "tapping", "runs", "shred"])]
            massive_techs = [t for t in guitar_techs if t not in speed_techs]
            if not speed_techs:
                speed_techs = guitar_techs[:2]
            if not massive_techs:
                massive_techs = guitar_techs[:2]
            inst["guitar"] = random.choice([
                f"Extremely fast {random.choice(speed_techs)}. Aggressive, highly technical shredding. Maximum intensity",
                f"Massive, soaring {random.choice(speed_techs)} sequence. Maximum energy. Fretboard melting",
                f"Wall of distorted guitars, {random.choice(massive_techs)}, relentless",
            ])
            inst["drums"] = random.choice([
                f"Full-force drumming, {random.choice(drum_techs)}, cymbal crashes on every downbeat",
                f"Thundering {random.choice(drum_techs)}, fills between every phrase",
            ])
            inst["bass"] = random.choice([
                "The bass locks into a complex, syncopated groove",
                "Bass and guitar in unison, crushing low end",
            ])
            if random.random() > 0.5:
                inst["keys"] = random.choice([
                    "Orchestral synth pads swell in the background to make the sound huge and triumphant",
                    "Massive synth strings rising underneath",
                    "Cinematic orchestral hits accent the downbeats",
                ])

        return PhaseInstrumentation(instruments=inst)

    @classmethod
    def design_section_type(cls, energy: EnergyLevel, phase_name: str, genre: Genre,
                            phase_index: int = 0, total_phases: int = 5) -> str:
        """Determine the Suno section label for a phase."""
        name_lower = phase_name.lower()

        # Name-based overrides first
        if "glitch" in name_lower or "break" in name_lower:
            return "Breakdown"
        if "solo" in name_lower or "shred" in name_lower:
            return random.choice(["Extended Guitar Solo", "Guitar Solo", "Instrumental Solo"])
        if "climax" in name_lower or "summit" in name_lower:
            return random.choice(["Epic Guitar Solo", "Climax Section", "Epic Instrumental"])
        if "outro" in name_lower or "aftermath" in name_lower or "fade" in name_lower:
            return "Outro"

        # Energy + position based
        if energy == EnergyLevel.WHISPER:
            if phase_index == 0:
                return random.choice(["Intro", "Ambient Intro", "Atmospheric Opening"])
            elif phase_index >= total_phases - 1:
                return "Outro"
            else:
                return "Ambient Interlude"

        if energy == EnergyLevel.SUBDUED and phase_index >= total_phases - 1:
            return "Outro"

        if energy == EnergyLevel.EXTREME:
            return random.choice(["Extended Guitar Solo", "Epic Instrumental", "Full Band Assault"])

        return "Instrumental"

    @classmethod
    def design_production(cls, genre: Genre, texture: ProductionTexture = None) -> str:
        """Build a production directive string for the composition header."""
        profile = get_genre_profile(genre)
        base = profile.production_style

        texture_overlays = {
            ProductionTexture.WALL_OF_SOUND: "Layered guitar tracks (4-6 layers), doubled vocals, maximum stereo width",
            ProductionTexture.INTIMATE: "Close-mic, minimal reverb, raw performance capture, breathing room",
            ProductionTexture.ATMOSPHERIC: "Long reverb tails, delay washes, spacious mix, textural layers",
            ProductionTexture.AGGRESSIVE: "Hard-clipped transients, aggressive compression, in-your-face mix",
            ProductionTexture.LO_FI: "Tape saturation, vinyl crackle, rolled-off highs, warm and worn",
            ProductionTexture.CINEMATIC: "Orchestral layering, wide dynamic range, dramatic automation",
            ProductionTexture.RAW: "Minimal processing, live room bleed, first-take energy",
            ProductionTexture.DENSE: "Every frequency occupied, compressed, maximalist, no gaps",
        }
        if texture and texture in texture_overlays:
            overlay = texture_overlays[texture]
            # Avoid duplicating terms already in base
            base_lower = base.lower()
            overlay_parts = [p.strip() for p in overlay.split(",")]
            unique_parts = [p for p in overlay_parts if p.strip().lower()[:15] not in base_lower]
            if unique_parts:
                return f"{base}, {', '.join(unique_parts)}"
        return base


class GlumaContributor:
    """
    Gluma — Lyricist, Melodist & Emotional Translator.
    Crafts lyrics, vocal delivery, spoken word injections,
    hooks, and melody direction for each phase.
    """

    THEME_VOCABULARY = {
        "freedom": ["horizon", "unbounded", "open sky", "chains breaking", "wingspan", "first breath"],
        "rebellion": ["uprising", "defiance", "torch", "storm the gates", "refuse", "unbroken"],
        "love": ["gravity", "collision", "orbit", "skin", "breath", "infinite"],
        "loss": ["ghost", "echo", "empty chair", "photograph", "silence", "residue"],
        "triumph": ["summit", "crown", "lightning", "roar", "ascent", "glory"],
        "darkness": ["abyss", "void", "shadow", "descent", "zero light", "static"],
        "hope": ["dawn", "crack of light", "seedling", "spark", "tomorrow", "beginning"],
        "chaos": ["fracture", "maelstrom", "overload", "static", "unraveling", "entropy"],
        "identity": ["mirror", "name", "mask", "underneath", "core", "becoming"],
        "technology": ["signal", "bandwidth", "circuit", "throttle", "frequency", "binary"],
    }

    SPOKEN_WORD_TEMPLATES = {
        "opening_declaration": [
            "Let's see how much bandwidth the fretboard can handle. Opening the throttle.",
            "This is where the signal meets the wire. No turning back.",
            "Every frequency accounted for. Nothing wasted. Let's go.",
            "The stage is set. The instruments are hungry. Feed them.",
        ],
        "mid_composition": [
            "And this is where it gets interesting.",
            "Hold on. The rules just changed.",
            "You felt that shift. Good. Stay with it.",
        ],
        "closing": [
            "The signal persists.",
            "That's the one.",
            "Nothing left but the echo.",
        ],
    }

    @classmethod
    def craft_spoken_intro(cls, theme: str = "", genre: Genre = Genre.ROCK, moods: List[Mood] = None) -> Optional[SpokenWord]:
        """Create a spoken word intro if the composition warrants one."""
        # Theme-aware spoken word — strongly preferred when theme exists
        if theme and theme.lower() in cls.THEME_VOCABULARY:
            vocab = cls.THEME_VOCABULARY[theme.lower()]
            templates = [
                # Vocab items mix nouns, adjectives and phrases ("empty chair",
                # "unbounded", "storm the gates"), so each template frames the
                # item as a word rather than slotting it into grammar.
                f"Start with a single frequency. Call it {random.choice(vocab)}.",
                f"{random.choice(vocab).capitalize()}. That's the word. Now let the instruments translate it.",
                f"One word tonight: {random.choice(vocab)}. We gave it the whole spectrum.",
                f"Hold onto one word. {random.choice(vocab).capitalize()}. Listen.",
            ]
        else:
            templates = cls.SPOKEN_WORD_TEMPLATES["opening_declaration"]

        # Match tone to mood
        primary_mood = moods[0] if moods else Mood.INTENSE
        mood_tone_map = {
            Mood.MELANCHOLIC: "quiet and deliberate",
            Mood.PEACEFUL: "soft and unhurried",
            Mood.ETHEREAL: "whispered, reverent",
            Mood.DREAMY: "half-awake, gentle",
            Mood.DARK: "low and ominous",
            Mood.AGGRESSIVE: "clipped, commanding",
            Mood.TRIUMPHANT: "calm and deliberate",
            Mood.CINEMATIC: "measured, theatrical",
            Mood.HAUNTING: "distant, barely there",
            Mood.NOSTALGIC: "warm, wistful",
            Mood.BITTERSWEET: "quiet, honest",
            Mood.RAW: "radically literal",
        }
        tone = mood_tone_map.get(primary_mood, "radically literal")

        # Match voice to mood
        if primary_mood in [Mood.MELANCHOLIC, Mood.ETHEREAL, Mood.DREAMY, Mood.HAUNTING]:
            voice = "female voice"
        elif primary_mood in [Mood.AGGRESSIVE, Mood.DARK, Mood.RAW]:
            voice = "single voice"
        else:
            voice = random.choice(["female voice", "single voice"])

        return SpokenWord(
            text=random.choice(templates),
            voice=voice,
            delivery=random.choice(["dry close-mic", "close-mic with slight room"]),
            tone=tone,
        )

    @classmethod
    def design_vocal_style(cls, genre: Genre, moods: List[Mood], has_lyrics: bool = False) -> str:
        """Determine the vocal style line for the composition header."""
        if not has_lyrics:
            if any(m in [Mood.CINEMATIC, Mood.TRIUMPHANT] for m in moods):
                return "Single spoken intro, then strictly instrumental"
            return "Strictly instrumental"

        mood_vocals = {
            Mood.AGGRESSIVE: "Powerful, aggressive vocal delivery with screamed accents",
            Mood.MELANCHOLIC: "Emotional, restrained vocal delivery with falsetto peaks",
            Mood.EUPHORIC: "Soaring, anthemic vocals with layered harmonies",
            Mood.DARK: "Brooding, low-register vocal with whispered verses",
            Mood.TRIUMPHANT: "Belting, powerful vocal rising through the song",
            Mood.RAW: "Raspy, unpolished delivery with genuine emotion",
            Mood.DREAMY: "Breathy, reverb-drenched vocal floating over the mix",
        }
        primary = moods[0] if moods else Mood.INTENSE
        return mood_vocals.get(primary, "Dynamic vocal performance, ranging from intimate to powerful")

    @classmethod
    def generate_phase_techniques(cls, section_type: str, genre: Genre) -> List[str]:
        """Pick contextual technique descriptors appropriate for a section type.
        These describe the *character* of the section, not specific instrument techniques
        (which are already in the instrumentation)."""
        section_techs = {
            "Extended Guitar Solo": ["Aggressive, highly technical progressive shredding"],
            "Epic Guitar Solo": ["Soaring melodic phrases building to triumphant climax"],
            "Guitar Solo": ["Expressive soloing with dynamic range"],
            "Instrumental Solo": ["Virtuoso performance with full band support"],
            "Breakdown": ["The rhythm section stops abruptly", "Frantic staccato riff using killswitch effect, sounding like a skipping record", "Odd time signature"],
            "Outro": ["The drums hit half-time for a heavy, sludgy groove", "One final screaming feedback note that slowly fades into static"],
            "Intro": [],
            "Ambient Intro": [],
            "Atmospheric Opening": [],
            "Climax Section": ["Everything converges. Maximum sonic density"],
            "Epic Instrumental": ["All instruments at full force, layered and massive"],
            "Full Band Assault": ["Relentless energy, no space left unfilled"],
        }
        return section_techs.get(section_type, [])


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 4: THE COMPOSER — Orchestrates voices into phases      ║
# ╚══════════════════════════════════════════════════════════════════╝

class PhaseComposer:
    """
    The central composition engine. Takes a creative intent
    and produces a multi-phase Composition object with full
    Suno bracket notation, driven by all three voices.
    """

    @classmethod
    def compose(
        cls,
        genre: Genre,
        moods: List[Mood],
        theme: str = "",
        title: str = "",
        tempo_start: int = 0,
        tempo_end: int = 0,
        texture: ProductionTexture = None,
        has_lyrics: bool = False,
        archetype_key: str = "",
        spoken_intro: bool = True,
        custom_phases: List[Dict] = None,
    ) -> Composition:
        """
        Full composition pipeline:
        1. Prime selects archetype and emotional arc
        2. Rezzy designs instrumentation and production per phase
        3. Gluma crafts vocal style, spoken word, and technique direction
        4. All three converge into a rendered Composition
        """

        profile = get_genre_profile(genre)

        # ── PRIME: Archetype & emotional arc ──
        if archetype_key and archetype_key in PrimeContributor.ARCHETYPES:
            archetype = {"key": archetype_key, **PrimeContributor.ARCHETYPES[archetype_key]}
        else:
            archetype = PrimeContributor.select_archetype(moods[0] if moods else Mood.INTENSE, genre, theme)

        emotional_arc = PrimeContributor.design_emotional_arc(archetype, moods)

        # ── Tempo ──
        if not tempo_start:
            tempo_start = profile.bpm_range[0] + (profile.bpm_range[1] - profile.bpm_range[0]) // 3
        if not tempo_end:
            tempo_end = tempo_start + random.choice([0, 20, 40])
            tempo_end = min(tempo_end, profile.bpm_range[1])

        tempo = TempoProgression(
            start_bpm=tempo_start,
            end_bpm=tempo_end if tempo_end != tempo_start else None,
            progression="building" if tempo_end > tempo_start else "constant",
        )

        # ── Mood strings for header ──
        mood_strings = [m.value for m in moods] if moods else [Mood.INTENSE.value]
        if len(mood_strings) < 2:
            mood_strings.append("Evolving")

        # ── Genre strings ──
        genre_strings = [profile.display_name]
        # Add descriptors as sub-genre flavor
        genre_strings.extend(profile.descriptors[:2])

        # ── GLUMA: Vocal style ──
        vocal_style = GlumaContributor.design_vocal_style(genre, moods, has_lyrics)

        # ── REZZY: Production ──
        production = RezzyContributor.design_production(genre, texture)

        # ── Build phases ──
        phase_names = archetype["phases"]
        energy_arc = archetype["energy_arc"]

        phases = []
        for i, phase_name in enumerate(phase_names):
            energy = energy_arc[i] if i < len(energy_arc) else EnergyLevel.MODERATE

            # Rezzy: section type
            section_type = RezzyContributor.design_section_type(
                energy, phase_name, genre, phase_index=i, total_phases=len(phase_names)
            )

            # Rezzy: instrumentation
            instrumentation = RezzyContributor.design_phase_instrumentation(
                CompositionPhase(name=phase_name), genre, energy, section_type
            )

            # Gluma: techniques
            techniques = GlumaContributor.generate_phase_techniques(section_type, genre)

            # Gluma: spoken word (only on first phase, if enabled)
            spoken = None
            if i == 0 and spoken_intro and not has_lyrics:
                spoken = GlumaContributor.craft_spoken_intro(theme, genre, moods)

            # Emotional descriptor from Prime — map to actual energy, not just cycle
            emotional_desc = emotional_arc[i] if i < len(emotional_arc) else ""
            energy_descs = {
                EnergyLevel.WHISPER: "Atmospheric and bare",
                EnergyLevel.SUBDUED: "Restrained, emotive",
                EnergyLevel.MODERATE: "Building momentum",
                EnergyLevel.HIGH: "Intensifying, powerful",
                EnergyLevel.EXTREME: "Maximum intensity",
            }
            energy_desc = energy_descs.get(energy, "")
            description = f"{energy_desc}. {emotional_desc.capitalize()}" if emotional_desc else energy_desc

            phase = CompositionPhase(
                name=phase_name,
                description=description.strip(),
                section_type=section_type,
                instrumentation=instrumentation,
                tempo_bpm=tempo_start + ((tempo_end - tempo_start) * i // max(len(phase_names) - 1, 1)) if tempo_end != tempo_start else None,
                energy=energy,
                techniques=techniques,
                spoken_word=spoken,
            )
            phases.append(phase)

        # ── Apply custom phase overrides ──
        if custom_phases:
            for cp in custom_phases:
                idx = cp.get("index")
                if idx is not None and idx < len(phases):
                    if "name" in cp:
                        phases[idx].name = cp["name"]
                    if "description" in cp:
                        phases[idx].description = cp["description"]
                    if "section_type" in cp:
                        phases[idx].section_type = cp["section_type"]
                    if "techniques" in cp:
                        phases[idx].techniques = cp["techniques"]

        # ── Assemble composition ──
        comp = Composition(
            title=title or f"{profile.display_name} — {archetype['key'].replace('_', ' ').title()}",
            genres=genre_strings,
            moods=mood_strings,
            tempo=tempo,
            vocal_style=vocal_style,
            production=production,
            phases=phases,
            voice_contributions={
                "Prime": f"Archetype: {archetype['key']} — {archetype['description']}",
                "Rezzy": f"Production: {production[:80]}...",
                "Gluma": f"Vocal: {vocal_style}",
            },
            tags=[genre.value, theme] + [m.value.lower() for m in moods],
        )

        return comp


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 5: SONG STRUCTURE TEMPLATES (from Music Bible)         ║
# ╚══════════════════════════════════════════════════════════════════╝

class SongTemplates:
    """
    Pre-built song structure templates from the Luma Rockstar Music Bible.
    These map to the Template A / B / C patterns.
    """

    TEMPLATES = {
        "verse_chorus": {
            "label": "Classic Verse-Chorus",
            "duration": "3:30-4:00",
            "sections": [
                ("Intro", 4, "Hooky riff", EnergyLevel.MODERATE),
                ("Verse 1", 16, "Story setup", EnergyLevel.MODERATE),
                ("Pre-Chorus", 4, "Tension building", EnergyLevel.HIGH),
                ("Chorus", 8, "Main hook, anthemic", EnergyLevel.HIGH),
                ("Verse 2", 16, "Story development", EnergyLevel.MODERATE),
                ("Pre-Chorus", 4, "Tension building", EnergyLevel.HIGH),
                ("Chorus", 8, "Main hook, anthemic", EnergyLevel.HIGH),
                ("Bridge", 8, "Contrast, elevation", EnergyLevel.SUBDUED),
                ("Guitar Solo", 8, "Optional solo section", EnergyLevel.HIGH),
                ("Final Chorus", 8, "Bigger, extended", EnergyLevel.EXTREME),
                ("Outro", 4, "Resolution", EnergyLevel.MODERATE),
            ],
        },
        "dynamic_build": {
            "label": "Dynamic Build",
            "duration": "4:00-5:00",
            "sections": [
                ("Intro", 4, "Minimal, atmospheric", EnergyLevel.WHISPER),
                ("Verse 1", 16, "Stripped, intimate", EnergyLevel.SUBDUED),
                ("Verse 2", 16, "Slight build", EnergyLevel.MODERATE),
                ("Chorus 1", 8, "Moderate energy", EnergyLevel.HIGH),
                ("Verse 3", 16, "Return to intimate", EnergyLevel.SUBDUED),
                ("Chorus 2", 8, "More intense", EnergyLevel.HIGH),
                ("Bridge", 8, "Maximum contrast", EnergyLevel.EXTREME),
                ("Final Chorus", 8, "Full energy, climax", EnergyLevel.EXTREME),
                ("Outro", 8, "Gradual fade or sudden stop", EnergyLevel.MODERATE),
            ],
        },
        "non_traditional": {
            "label": "Non-Traditional",
            "duration": "3:00-6:00+",
            "sections": [
                ("Section A", 8, "Unusual structure", EnergyLevel.MODERATE),
                ("Section B", 8, "Contrasting section", EnergyLevel.HIGH),
                ("Section C", 8, "Development", EnergyLevel.SUBDUED),
                ("Return to A", 8, "Variation on opening", EnergyLevel.MODERATE),
                ("Section D", 8, "Surprise element", EnergyLevel.EXTREME),
                ("Climax", 8, "All elements combined", EnergyLevel.EXTREME),
                ("Resolution", 8, "Stripped or extended", EnergyLevel.SUBDUED),
            ],
        },
        "instrumental_epic": {
            "label": "Instrumental Epic",
            "duration": "5:00-8:00",
            "sections": [
                ("Ambient Intro", 8, "Drone or texture, setting the world", EnergyLevel.WHISPER),
                ("The Build", 16, "Emotive melody emerges", EnergyLevel.SUBDUED),
                ("The Ignition", 16, "Full band enters, energy rises", EnergyLevel.HIGH),
                ("The Shred", 16, "Technical showcase, maximum intensity", EnergyLevel.EXTREME),
                ("The Breakdown", 8, "Abrupt shift, deconstruction", EnergyLevel.SUBDUED),
                ("The Climax", 16, "Soaring peak, everything at once", EnergyLevel.EXTREME),
                ("The Fade", 8, "Decay into silence or static", EnergyLevel.WHISPER),
            ],
        },
        "ballad": {
            "label": "Ballad",
            "duration": "4:00-5:30",
            "sections": [
                ("Intro", 4, "Piano or acoustic guitar, bare", EnergyLevel.WHISPER),
                ("Verse 1", 16, "Vulnerable, close-mic vocal", EnergyLevel.SUBDUED),
                ("Chorus", 8, "Emotional swell, strings enter", EnergyLevel.MODERATE),
                ("Verse 2", 16, "Deeper into the story", EnergyLevel.SUBDUED),
                ("Chorus", 8, "Fuller, drums enter", EnergyLevel.HIGH),
                ("Bridge", 8, "Key change, emotional peak", EnergyLevel.HIGH),
                ("Final Chorus", 8, "Full band, maximum emotion", EnergyLevel.EXTREME),
                ("Outro", 8, "Return to bare opening, resolution", EnergyLevel.WHISPER),
            ],
        },
    }

    @classmethod
    def get(cls, key: str) -> Optional[Dict]:
        return cls.TEMPLATES.get(key)

    @classmethod
    def list_templates(cls) -> List[Dict]:
        return [{"key": k, "label": v["label"], "duration": v["duration"]} for k, v in cls.TEMPLATES.items()]

    @classmethod
    def to_phases(cls, template_key: str, genre: Genre) -> List[CompositionPhase]:
        """Convert a song template into CompositionPhases."""
        template = cls.TEMPLATES.get(template_key)
        if not template:
            return []

        phases = []
        sections = template["sections"]
        for i, (name, bars, desc, energy) in enumerate(sections):
            section_type = RezzyContributor.design_section_type(
                energy, name, genre, phase_index=i, total_phases=len(sections)
            )
            instrumentation = RezzyContributor.design_phase_instrumentation(
                CompositionPhase(name=name), genre, energy, section_type
            )
            techniques = GlumaContributor.generate_phase_techniques(section_type, genre)

            phases.append(CompositionPhase(
                name=name,
                description=f"{desc}. {bars} bars",
                section_type=section_type,
                instrumentation=instrumentation,
                energy=energy,
                techniques=techniques,
            ))
        return phases


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 6: ALBUM & SETLIST INTELLIGENCE                       ║
# ╚══════════════════════════════════════════════════════════════════╝

@dataclass
class TrackRecord:
    """Rich metadata for a composed track."""
    track_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = "Untitled"
    composition: Optional[Composition] = None
    suno_prompt: str = ""
    genre: Genre = Genre.ROCK
    moods: List[Mood] = field(default_factory=list)
    tempo_bpm: int = 120
    duration_seconds: int = 240
    lyrics: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    voice_contributions: Dict[str, str] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    energy_peak: EnergyLevel = EnergyLevel.HIGH
    album_id: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            "track_id": self.track_id,
            "title": self.title,
            "genre": self.genre.value,
            "moods": [m.value for m in self.moods],
            "tempo_bpm": self.tempo_bpm,
            "duration_seconds": self.duration_seconds,
            "has_lyrics": self.lyrics is not None,
            "created_at": self.created_at,
            "energy_peak": self.energy_peak.value,
            "tags": self.tags,
            "suno_prompt_preview": self.suno_prompt[:200] + "..." if len(self.suno_prompt) > 200 else self.suno_prompt,
        }


class AlbumArchitect:
    """
    Intelligent album sequencing from the Music Bible.
    Tracks are not just lists — they follow an energy arc
    with intentional positioning.
    """

    # Track sequencing guidance from Music Bible
    POSITION_ROLES = {
        1: ("Hook immediately, set tone", EnergyLevel.HIGH),
        2: ("Confirm identity", EnergyLevel.HIGH),
        3: ("First single candidate", EnergyLevel.HIGH),
        4: ("Deepen the world", EnergyLevel.MODERATE),
        5: ("Deepen the world", EnergyLevel.MODERATE),
        6: ("Deepen the world", EnergyLevel.MODERATE),
        7: ("Midpoint shift, change of pace", EnergyLevel.SUBDUED),
        8: ("Build to climax", EnergyLevel.HIGH),
        9: ("Build to climax", EnergyLevel.HIGH),
        10: ("Peak moment, emotional high", EnergyLevel.EXTREME),
        11: ("Resolution, departure", EnergyLevel.SUBDUED),
        12: ("Closing statement", EnergyLevel.MODERATE),
    }

    @classmethod
    def suggest_sequence(cls, tracks: List[TrackRecord]) -> List[TrackRecord]:
        """Re-order tracks to follow album sequencing principles."""
        if len(tracks) <= 1:
            return tracks

        high_energy = [t for t in tracks if t.energy_peak in [EnergyLevel.HIGH, EnergyLevel.EXTREME]]
        mid_energy = [t for t in tracks if t.energy_peak == EnergyLevel.MODERATE]
        low_energy = [t for t in tracks if t.energy_peak in [EnergyLevel.SUBDUED, EnergyLevel.WHISPER]]

        sequenced = []
        # Opener: strongest high-energy track
        if high_energy:
            sequenced.append(high_energy.pop(0))
        # Tracks 2-3: more high energy
        while high_energy and len(sequenced) < 3:
            sequenced.append(high_energy.pop(0))
        # Mid-album: mix
        while mid_energy and len(sequenced) < 6:
            sequenced.append(mid_energy.pop(0))
        # Track 7: breath
        if low_energy:
            sequenced.append(low_energy.pop(0))
        # Build back up
        remaining = high_energy + mid_energy + low_energy
        sequenced.extend(remaining)

        return sequenced

    @classmethod
    def analyze_flow(cls, tracks: List[TrackRecord]) -> Dict:
        """Analyze the energy flow of a track sequence."""
        if not tracks:
            return {"status": "empty"}

        energies = [t.energy_peak for t in tracks]
        energy_values = {EnergyLevel.WHISPER: 1, EnergyLevel.SUBDUED: 2,
                         EnergyLevel.MODERATE: 3, EnergyLevel.HIGH: 4, EnergyLevel.EXTREME: 5}

        values = [energy_values.get(e, 3) for e in energies]
        peak_pos = values.index(max(values)) + 1
        genres = list(set(t.genre.value for t in tracks))

        return {
            "track_count": len(tracks),
            "peak_position": f"Track {peak_pos}",
            "energy_curve": [e.value for e in energies],
            "genres_used": genres,
            "has_breath_track": any(e in [EnergyLevel.WHISPER, EnergyLevel.SUBDUED] for e in energies[3:8]),
            "opens_strong": values[0] >= 4 if values else False,
            "closes_resolved": values[-1] <= 3 if values else False,
        }


@dataclass
class AlbumRecord:
    """Album with intelligent sequencing."""
    album_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = "Untitled Album"
    artist: str = "Luma Rockstar"
    album_type: str = "statement"  # "statement", "collection", "evolution"
    concept: Optional[str] = None
    tracks: List[TrackRecord] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def add_track(self, track: TrackRecord):
        track.album_id = self.album_id
        self.tracks.append(track)

    def auto_sequence(self):
        self.tracks = AlbumArchitect.suggest_sequence(self.tracks)

    def analyze(self) -> Dict:
        return AlbumArchitect.analyze_flow(self.tracks)

    def to_dict(self) -> Dict:
        return {
            "album_id": self.album_id,
            "title": self.title,
            "artist": self.artist,
            "album_type": self.album_type,
            "concept": self.concept,
            "track_count": len(self.tracks),
            "tracks": [t.to_dict() for t in self.tracks],
            "analysis": self.analyze(),
        }


class SetlistArchitect:
    """
    Setlist planning with energy arc from the Music Bible.
    OPENING → EARLY SET → MIDDLE (breath) → BUILD → CLIMAX → ENCORE
    """

    @classmethod
    def build_setlist(cls, tracks: List[TrackRecord], duration_target: int = 3600) -> Dict:
        """Auto-build an intelligent setlist."""
        if not tracks:
            return {"error": "No tracks available"}

        # Sort by energy for intelligent placement
        by_energy = sorted(tracks, key=lambda t: {
            EnergyLevel.EXTREME: 5, EnergyLevel.HIGH: 4, EnergyLevel.MODERATE: 3,
            EnergyLevel.SUBDUED: 2, EnergyLevel.WHISPER: 1
        }.get(t.energy_peak, 3), reverse=True)

        main_set = []
        encore = []
        current_duration = 0

        sections = {
            "opening": [],     # 2-3 high energy
            "early": [],       # mix of hits and deep cuts
            "middle": [],      # breath, slower song
            "build": [],       # fan favorites, rising energy
            "climax": [],      # biggest hits
        }

        for track in by_energy:
            if current_duration >= duration_target:
                break

            if len(sections["opening"]) < 2 and track.energy_peak in [EnergyLevel.HIGH, EnergyLevel.EXTREME]:
                sections["opening"].append(track)
            elif len(sections["climax"]) < 2 and track.energy_peak == EnergyLevel.EXTREME:
                sections["climax"].append(track)
            elif len(sections["middle"]) < 1 and track.energy_peak in [EnergyLevel.SUBDUED, EnergyLevel.WHISPER]:
                sections["middle"].append(track)
            elif len(sections["build"]) < 3:
                sections["build"].append(track)
            else:
                sections["early"].append(track)

            current_duration += track.duration_seconds

        # Assemble in order
        for section_name in ["opening", "early", "middle", "build", "climax"]:
            main_set.extend(sections[section_name])

        # Last high-energy track becomes encore
        if main_set and main_set[-1].energy_peak in [EnergyLevel.HIGH, EnergyLevel.EXTREME]:
            encore.append(main_set.pop())

        return {
            "main_set": [t.to_dict() for t in main_set],
            "encore": [t.to_dict() for t in encore],
            "total_duration_seconds": sum(t.duration_seconds for t in main_set + encore),
            "energy_arc": [t.energy_peak.value for t in main_set + encore],
            "sections": {k: len(v) for k, v in sections.items()},
        }


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 7: GENRE FUSION ENGINE                                 ║
# ╚══════════════════════════════════════════════════════════════════╝

class GenreFusion:
    """
    Percentage-based genre blending from the Music Bible.
    Primary genre remains dominant (70%+), secondary adds flavor (30%-).
    """

    @classmethod
    def fuse(cls, primary: Genre, secondary: Genre, blend_pct: int = 25) -> Dict:
        """Create a fused genre description."""
        p = get_genre_profile(primary)
        s = get_genre_profile(secondary)

        blend_pct = max(5, min(45, blend_pct))
        primary_pct = 100 - blend_pct

        fused_descriptors = p.descriptors[:2] + s.descriptors[:1]
        fused_instruments = list(set(p.key_instruments[:3] + s.key_instruments[:2]))
        fused_techniques = list(set(p.signature_techniques[:2] + s.signature_techniques[:1]))

        bpm_low = (p.bpm_range[0] * primary_pct + s.bpm_range[0] * blend_pct) // 100
        bpm_high = (p.bpm_range[1] * primary_pct + s.bpm_range[1] * blend_pct) // 100

        return {
            "display_name": f"{p.display_name} × {s.display_name}",
            "blend": f"{primary_pct}% {p.display_name} / {blend_pct}% {s.display_name}",
            "descriptors": fused_descriptors,
            "instruments": fused_instruments,
            "techniques": fused_techniques,
            "bpm_range": (bpm_low, bpm_high),
            "production": f"{p.production_style} with elements of {s.production_style.lower()}",
        }


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 8: PERSONA SYSTEM                                      ║
# ╚══════════════════════════════════════════════════════════════════╝

@dataclass
class MusicianPersona:
    """The evolving musician identity."""
    name: str = "Luma"
    stage: PersonaStage = PersonaStage.EMERGING
    mode: PerformanceMode = PerformanceMode.STUDIO
    mood: Mood = Mood.INTENSE
    energy: EnergyLevel = EnergyLevel.HIGH
    tracks_created: int = 0
    achievements: List[str] = field(default_factory=list)
    voice_balance: Dict[str, float] = field(default_factory=lambda: {
        "prime": 0.33, "rezzy": 0.34, "gluma": 0.33
    })
    unlocked_modes: List[str] = field(default_factory=lambda: ["studio"])

    def record_creation(self):
        self.tracks_created += 1
        self._check_evolution()

    def _check_evolution(self):
        for stage in PersonaStage:
            if self.tracks_created >= stage.tracks_needed:
                if stage != self.stage:
                    self.stage = stage
                    self._unlock_modes(stage)

    def _unlock_modes(self, stage: PersonaStage):
        unlock_map = {
            PersonaStage.LOCAL: ["live", "acoustic"],
            PersonaStage.RISING: ["improv", "collaborative"],
            PersonaStage.ESTABLISHED: ["conceptual", "jam"],
            PersonaStage.CRITICAL: ["reflective"],
            PersonaStage.HEADLINER: ["arena"],
            PersonaStage.LEGEND: ["tribute"],
        }
        new_modes = unlock_map.get(stage, [])
        for m in new_modes:
            if m not in self.unlocked_modes:
                self.unlocked_modes.append(m)
                self.achievements.append(f"Unlocked {m} mode at {stage.label}")

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "stage": self.stage.label,
            "mode": self.mode.value,
            "mood": self.mood.value,
            "energy": self.energy.value,
            "tracks_created": self.tracks_created,
            "next_stage_at": next(
                (s.tracks_needed for s in PersonaStage if s.tracks_needed > self.tracks_created),
                None
            ),
            "unlocked_modes": self.unlocked_modes,
            "achievements": self.achievements[-5:],
            "voice_balance": self.voice_balance,
        }


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 9: MUSIC LIBRARY                                       ║
# ╚══════════════════════════════════════════════════════════════════╝

class MusicLibrary:
    """Indexed library with multi-axis search."""

    def __init__(self):
        self.tracks: Dict[str, TrackRecord] = {}
        self.albums: Dict[str, AlbumRecord] = {}
        self._genre_index: Dict[str, List[str]] = {}
        self._tag_index: Dict[str, List[str]] = {}
        self._mood_index: Dict[str, List[str]] = {}

    def add_track(self, track: TrackRecord):
        self.tracks[track.track_id] = track
        # Index
        g = track.genre.value
        self._genre_index.setdefault(g, []).append(track.track_id)
        for tag in track.tags:
            self._tag_index.setdefault(tag, []).append(track.track_id)
        for mood in track.moods:
            self._mood_index.setdefault(mood.value, []).append(track.track_id)

    def add_album(self, album: AlbumRecord):
        self.albums[album.album_id] = album

    def search_genre(self, genre: Genre) -> List[TrackRecord]:
        ids = self._genre_index.get(genre.value, [])
        return [self.tracks[tid] for tid in ids if tid in self.tracks]

    def search_tag(self, tag: str) -> List[TrackRecord]:
        ids = self._tag_index.get(tag, [])
        return [self.tracks[tid] for tid in ids if tid in self.tracks]

    def search_mood(self, mood: Mood) -> List[TrackRecord]:
        ids = self._mood_index.get(mood.value, [])
        return [self.tracks[tid] for tid in ids if tid in self.tracks]

    def stats(self) -> Dict:
        return {
            "total_tracks": len(self.tracks),
            "total_albums": len(self.albums),
            "genres": {g: len(ids) for g, ids in self._genre_index.items()},
            "moods": {m: len(ids) for m, ids in self._mood_index.items()},
            "top_tags": sorted(
                [(t, len(ids)) for t, ids in self._tag_index.items()],
                key=lambda x: x[1], reverse=True
            )[:10],
        }

    def export_json(self, filepath: str):
        data = {
            "tracks": {tid: t.to_dict() for tid, t in self.tracks.items()},
            "albums": {aid: a.to_dict() for aid, a in self.albums.items()},
            "exported_at": datetime.now().isoformat(),
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 10: COMMAND PROCESSOR                                   ║
# ║  The full category:action --param="value" system                 ║
# ╚══════════════════════════════════════════════════════════════════╝

class CommandParser:
    """
    Parses both command syntaxes:
      - /command subcommand --flag=value      (Rockstar v1 style)
      - category:action --param="value"       (COMMANDS.md style)
    """

    @staticmethod
    def parse(raw: str) -> Dict:
        raw = raw.strip()
        result = {"category": "", "action": "", "params": {}, "args": [], "raw": raw}

        # Detect category:action syntax
        if ":" in raw.split()[0] if raw.split() else "" and not raw.startswith("/"):
            first = raw.split()[0]
            parts = first.split(":", 1)
            result["category"] = parts[0].lower()
            result["action"] = parts[1].lower() if len(parts) > 1 else ""
            remainder = raw[len(first):].strip()
        elif raw.startswith("/"):
            parts = raw.lstrip("/").split()
            result["category"] = parts[0].lower() if parts else ""
            result["action"] = parts[1].lower() if len(parts) > 1 else ""
            remainder = " ".join(parts[2:]) if len(parts) > 2 else ""
        else:
            parts = raw.split()
            result["category"] = parts[0].lower() if parts else ""
            result["action"] = parts[1].lower() if len(parts) > 1 else ""
            remainder = " ".join(parts[2:]) if len(parts) > 2 else ""

        # Parse --param="value" and --param=value and --flag
        param_pattern = r'--(\w+)(?:=(?:"([^"]*)"|([\S]+)))?'
        for match in re.finditer(param_pattern, remainder):
            key = match.group(1)
            value = match.group(2) if match.group(2) is not None else match.group(3)
            result["params"][key] = value if value is not None else True

        # Remaining positional args (not flags)
        cleaned = re.sub(param_pattern, "", remainder).strip()
        if cleaned:
            result["args"] = [a.strip('"').strip("'") for a in cleaned.split() if a]

        return result


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 11: THE MAIN ENGINE — LumaMusician                     ║
# ╚══════════════════════════════════════════════════════════════════╝

class LumaMusician:
    """
    The comprehensive Luma Musician engine.
    Integrates all systems: phase composition, voice contributions,
    genre intelligence, album/setlist architecture, persona evolution,
    and the full command interface.
    """

    VERSION = "2.0.0"

    def __init__(self, name: str = "Luma"):
        self.persona = MusicianPersona(name=name)
        self.library = MusicLibrary()
        self.active_album: Optional[AlbumRecord] = None
        self.command_history: List[Dict] = []

        # Command routing
        self._handlers: Dict[str, Callable] = {
            # Music commands
            "compose": self._cmd_compose,
            "music": self._cmd_music,
            # Track/library management
            "track": self._cmd_track,
            "album": self._cmd_album,
            "setlist": self._cmd_setlist,
            "library": self._cmd_library,
            # Persona
            "performance": self._cmd_performance,
            # Creative
            "suggest": self._cmd_suggest,
            "fuse": self._cmd_fuse,
            "template": self._cmd_template,
            # Utility
            "help": self._cmd_help,
            "status": self._cmd_status,
        }

    def execute(self, raw_command: str) -> Dict:
        """Execute any command string."""
        parsed = CommandParser.parse(raw_command)
        self.command_history.append({"command": raw_command, "parsed": parsed, "at": datetime.now().isoformat()})

        handler = self._handlers.get(parsed["category"])
        if handler:
            return handler(parsed)

        return {
            "error": f"Unknown command: {parsed['category']}",
            "available": list(self._handlers.keys()),
            "hint": "Try: compose, music:write, music:produce, album, setlist, performance, help",
        }

    # ──────────────────────────────────────────────────────
    # COMPOSE — the flagship command
    # ──────────────────────────────────────────────────────

    def _cmd_compose(self, parsed: Dict) -> Dict:
        """
        /compose [genre] [mood] --theme="..." --title="..." --tempo=120
        --texture=cinematic --archetype=the_cycle --spoken=true
        """
        params = parsed["params"]
        args = parsed["args"]
        action = parsed["action"]

        # Genre — first positional (lands in 'action' from parser)
        genre_str = action if action else (args[0] if args else params.get("genre", "alternative"))
        genre = self._resolve_genre(genre_str)

        # Moods — second positional (lands in args[0] if genre was in action)
        if action:
            mood_str = args[0] if args else params.get("mood", "intense")
        else:
            mood_str = args[1] if len(args) > 1 else params.get("mood", "intense")
        moods = self._resolve_moods(mood_str)

        # Other params
        theme = params.get("theme", "")
        title = params.get("title", "")
        tempo_start = int(params.get("tempo", 0))
        tempo_end = int(params.get("tempo_end", 0))
        texture_str = params.get("texture", "")
        texture = self._resolve_texture(texture_str)
        archetype = params.get("archetype", "")
        spoken = str(params.get("spoken", "true")).lower() != "false"
        has_lyrics = str(params.get("lyrics", "false")).lower() == "true"

        # Compose
        composition = PhaseComposer.compose(
            genre=genre,
            moods=moods,
            theme=theme,
            title=title,
            tempo_start=tempo_start,
            tempo_end=tempo_end,
            texture=texture,
            has_lyrics=has_lyrics,
            archetype_key=archetype,
            spoken_intro=spoken,
        )

        # Create track record
        prompt = composition.render()
        track = TrackRecord(
            title=composition.title if composition.title != "Untitled" else title or f"{genre.value.title()} Composition",
            composition=composition,
            suno_prompt=prompt,
            genre=genre,
            moods=moods,
            tempo_bpm=composition.tempo.start_bpm,
            voice_contributions=composition.voice_contributions,
            tags=composition.tags,
            energy_peak=max(
                (p.energy for p in composition.phases),
                key=lambda e: {EnergyLevel.WHISPER: 1, EnergyLevel.SUBDUED: 2,
                               EnergyLevel.MODERATE: 3, EnergyLevel.HIGH: 4, EnergyLevel.EXTREME: 5}.get(e, 3),
                default=EnergyLevel.HIGH
            ),
        )

        self.library.add_track(track)
        self.persona.record_creation()

        if self.active_album:
            self.active_album.add_track(track)

        return {
            "status": "composed",
            "track_id": track.track_id,
            "title": track.title,
            "suno_prompt": prompt,
            "voice_contributions": composition.voice_contributions,
            "phases": [p.name for p in composition.phases],
            "archetype": composition.voice_contributions.get("Prime", ""),
            "persona_stage": self.persona.stage.label,
        }

    # ──────────────────────────────────────────────────────
    # MUSIC — category:action commands from COMMANDS.md
    # ──────────────────────────────────────────────────────

    def _cmd_music(self, parsed: Dict) -> Dict:
        action = parsed["action"]
        params = parsed["params"]

        if action == "write":
            structure = params.get("structure", "verse_chorus")
            genre_str = params.get("genre", "alternative")
            genre = self._resolve_genre(genre_str)
            template = SongTemplates.get(structure)

            if not template:
                return {"error": f"Unknown structure: {structure}", "available": list(SongTemplates.TEMPLATES.keys())}

            phases = SongTemplates.to_phases(structure, genre)
            return {
                "status": "songwriting_template",
                "template": template["label"],
                "duration": template["duration"],
                "sections": [{"name": p.name, "description": p.description, "energy": p.energy.value} for p in phases],
                "lyric_principles": ["Show, don't tell", "Universal specific", "Conversational language", "Emotional truth"],
                "melody_guidelines": ["Comfortable range", "Varied contour", "Syncopated rhythm", "Memorable hooks"],
            }

        elif action == "produce":
            context = params.get("context", "studio")
            texture_str = params.get("texture", "wall_of_sound")
            genre_str = params.get("genre", "alternative")
            genre = self._resolve_genre(genre_str)
            texture = self._resolve_texture(texture_str)
            production = RezzyContributor.design_production(genre, texture)

            return {
                "status": "production_approach",
                "context": context,
                "texture": texture_str,
                "production_directive": production,
                "philosophy": [
                    "Serve the song, not the production",
                    "Emotion is the target",
                    "Create a cohesive sonic world",
                    "Honor the performance",
                    "Know when to stop",
                ],
            }

        elif action == "genre":
            primary_str = params.get("primary", "alternative")
            secondary_str = params.get("secondary", "")
            primary = self._resolve_genre(primary_str)

            if secondary_str:
                secondary = self._resolve_genre(secondary_str)
                blend = int(params.get("blend", 25))
                fusion = GenreFusion.fuse(primary, secondary, blend)
                return {"status": "genre_fusion", **fusion}
            else:
                profile = get_genre_profile(primary)
                return {
                    "status": "genre_profile",
                    "genre": profile.display_name,
                    "descriptors": profile.descriptors,
                    "subgenres": profile.subgenres,
                    "bpm_range": f"{profile.bpm_range[0]}-{profile.bpm_range[1]}",
                    "reference_artists": profile.reference_artists,
                    "signature_techniques": profile.signature_techniques,
                    "fusion_partners": [g.value for g in profile.fusion_partners],
                }

        elif action == "live":
            adaptation = params.get("adaptation", "arrangement")
            venue = params.get("venue", "arena")

            return {
                "status": "live_adaptation",
                "adaptation": adaptation,
                "venue": venue,
                "principles": [
                    "Maintain song identity",
                    "Enhance energy and engagement",
                    "Create crowd participation moments",
                    "Allow for improvisation",
                    "Build set flow (energy arc)",
                ],
                "arena_adaptations": [
                    "Extended intros for crowd anticipation",
                    "Longer sustains for big spaces",
                    "Exaggerated dynamics (quieter quiets, louder louds)",
                    "Clear arrangements for arena acoustics",
                    "Visual moments built into the set",
                ],
            }

        return {"error": f"Unknown music action: {action}", "available": ["write", "produce", "genre", "live"]}

    # ──────────────────────────────────────────────────────
    # TRACK / ALBUM / SETLIST / LIBRARY
    # ──────────────────────────────────────────────────────

    def _cmd_track(self, parsed: Dict) -> Dict:
        action = parsed["action"] or (parsed["args"][0] if parsed["args"] else "list")
        params = parsed["params"]

        if action == "list":
            tracks = list(self.library.tracks.values())[-10:]
            return {
                "status": "track_list",
                "count": len(self.library.tracks),
                "tracks": [t.to_dict() for t in tracks],
            }

        elif action == "info":
            tid = parsed["args"][0] if parsed["args"] else params.get("id", "")
            track = self.library.tracks.get(tid)
            if not track:
                return {"error": f"Track not found: {tid}"}
            return {"status": "track_info", "track": track.to_dict(), "suno_prompt": track.suno_prompt}

        elif action == "prompt":
            tid = parsed["args"][0] if parsed["args"] else params.get("id", "")
            track = self.library.tracks.get(tid)
            if not track:
                return {"error": f"Track not found: {tid}"}
            return {"status": "prompt", "track_id": tid, "title": track.title, "suno_prompt": track.suno_prompt}

        return {"error": f"Unknown track action: {action}"}

    def _cmd_album(self, parsed: Dict) -> Dict:
        action = parsed["action"] or (parsed["args"][0] if parsed["args"] else "list")
        params = parsed["params"]

        if action == "create":
            title = params.get("title", parsed["args"][0] if parsed["args"] else "Untitled Album")
            album_type = params.get("type", "statement")
            concept = params.get("concept", None)

            album = AlbumRecord(title=title, artist=self.persona.name, album_type=album_type, concept=concept)
            self.library.add_album(album)
            self.active_album = album

            return {
                "status": "album_created",
                "album_id": album.album_id,
                "title": album.title,
                "type": album_type,
                "concept": concept,
            }

        elif action == "sequence":
            if not self.active_album:
                return {"error": "No active album"}
            self.active_album.auto_sequence()
            return {
                "status": "album_sequenced",
                "track_order": [t.title for t in self.active_album.tracks],
                "analysis": self.active_album.analyze(),
            }

        elif action == "info":
            if not self.active_album:
                return {"error": "No active album"}
            return {"status": "album_info", "album": self.active_album.to_dict()}

        elif action == "list":
            return {
                "status": "album_list",
                "albums": [{"id": a.album_id, "title": a.title, "tracks": len(a.tracks)}
                           for a in self.library.albums.values()],
            }

        return {"error": f"Unknown album action: {action}"}

    def _cmd_setlist(self, parsed: Dict) -> Dict:
        action = parsed["action"] or "build"
        params = parsed["params"]

        if action == "build":
            duration = int(params.get("duration", 3600))
            tracks = list(self.library.tracks.values())
            result = SetlistArchitect.build_setlist(tracks, duration)
            return {"status": "setlist_built", **result}

        return {"error": f"Unknown setlist action: {action}"}

    def _cmd_library(self, parsed: Dict) -> Dict:
        action = parsed["action"] or "stats"

        if action == "stats":
            return {"status": "library_stats", **self.library.stats()}

        elif action == "search":
            params = parsed["params"]
            search_type = params.get("type", "genre")
            query = params.get("query", "")

            if search_type == "genre":
                genre = self._resolve_genre(query)
                results = self.library.search_genre(genre)
            elif search_type == "mood":
                mood = self._resolve_mood(query)
                results = self.library.search_mood(mood)
            elif search_type == "tag":
                results = self.library.search_tag(query)
            else:
                results = []

            return {
                "status": "search_results",
                "query": query,
                "type": search_type,
                "count": len(results),
                "results": [t.to_dict() for t in results[:10]],
            }

        elif action == "export":
            filepath = parsed["params"].get("path", "luma_library.json")
            self.library.export_json(filepath)
            return {"status": "exported", "filepath": filepath}

        return {"error": f"Unknown library action: {action}"}

    # ──────────────────────────────────────────────────────
    # PERFORMANCE / PERSONA
    # ──────────────────────────────────────────────────────

    def _cmd_performance(self, parsed: Dict) -> Dict:
        action = parsed["action"] or "status"
        params = parsed["params"]
        args = parsed["args"]

        if action == "mode":
            mode_str = args[0] if args else params.get("mode", "")
            if not mode_str:
                return {"status": "current_mode", "mode": self.persona.mode.value, "unlocked": self.persona.unlocked_modes}
            try:
                new_mode = PerformanceMode(mode_str.lower())
                if new_mode.value not in self.persona.unlocked_modes:
                    return {"error": f"Mode '{new_mode.value}' not yet unlocked", "unlocked": self.persona.unlocked_modes}
                self.persona.mode = new_mode
                return {"status": "mode_changed", "mode": new_mode.value}
            except ValueError:
                return {"error": f"Unknown mode: {mode_str}"}

        elif action == "mood":
            mood_str = args[0] if args else params.get("mood", "")
            if not mood_str:
                return {"status": "current_mood", "mood": self.persona.mood.value}
            self.persona.mood = self._resolve_mood(mood_str)
            return {"status": "mood_changed", "mood": self.persona.mood.value}

        elif action == "energy":
            energy_str = args[0] if args else params.get("energy", "")
            if not energy_str:
                return {"status": "current_energy", "energy": self.persona.energy.value}
            try:
                self.persona.energy = EnergyLevel(energy_str.lower())
                return {"status": "energy_changed", "energy": self.persona.energy.value}
            except ValueError:
                return {"error": f"Unknown energy level: {energy_str}"}

        elif action == "balance":
            prime = float(params.get("prime", 0.33))
            rezzy = float(params.get("rezzy", 0.34))
            gluma = float(params.get("gluma", 0.33))
            total = prime + rezzy + gluma
            self.persona.voice_balance = {"prime": prime/total, "rezzy": rezzy/total, "gluma": gluma/total}
            return {"status": "balance_set", "voice_balance": self.persona.voice_balance}

        elif action == "status":
            return {"status": "persona", **self.persona.to_dict()}

        return {"error": f"Unknown performance action: {action}"}

    # ──────────────────────────────────────────────────────
    # SUGGEST / FUSE / TEMPLATE / HELP / STATUS
    # ──────────────────────────────────────────────────────

    def _cmd_suggest(self, parsed: Dict) -> Dict:
        action = parsed["action"] or (parsed["args"][0] if parsed["args"] else "general")

        if action == "archetype":
            return {
                "status": "archetypes",
                "archetypes": {
                    k: {"description": v["description"], "phases": v["phases"]}
                    for k, v in PrimeContributor.ARCHETYPES.items()
                },
            }

        elif action == "genre":
            return {
                "status": "genre_suggestions",
                "genres": [{"genre": g.value, "display": p.display_name, "descriptors": p.descriptors[:2]}
                           for g, p in GENRE_PROFILES.items()],
            }

        elif action == "theme":
            return {"status": "theme_suggestions", "themes": list(GlumaContributor.THEME_VOCABULARY.keys())}

        elif action == "next":
            stats = self.library.stats()
            represented = set(stats["genres"].keys())
            all_genres = [g.value for g in Genre]
            underrepresented = [g for g in all_genres if g not in represented]

            return {
                "status": "next_track_suggestion",
                "underrepresented_genres": underrepresented[:5],
                "current_mood": self.persona.mood.value,
                "current_mode": self.persona.mode.value,
                "suggestion": f"Try composing a {random.choice(underrepresented) if underrepresented else 'rock'} track in {self.persona.mood.value.lower()} mood",
            }

        return {
            "status": "suggestions",
            "categories": ["archetype", "genre", "theme", "next"],
            "hint": "Try: /suggest archetype, /suggest genre, /suggest theme, /suggest next",
        }

    def _cmd_fuse(self, parsed: Dict) -> Dict:
        params = parsed["params"]
        primary = self._resolve_genre(params.get("primary", parsed["args"][0] if parsed["args"] else "rock"))
        secondary = self._resolve_genre(params.get("secondary", parsed["args"][1] if len(parsed["args"]) > 1 else "electronic"))
        blend = int(params.get("blend", 25))
        return {"status": "fusion", **GenreFusion.fuse(primary, secondary, blend)}

    def _cmd_template(self, parsed: Dict) -> Dict:
        action = parsed["action"] or "list"

        if action == "list":
            return {"status": "templates", "templates": SongTemplates.list_templates()}

        elif action == "info":
            key = parsed["args"][0] if parsed["args"] else parsed["params"].get("key", "verse_chorus")
            template = SongTemplates.get(key)
            if not template:
                return {"error": f"Unknown template: {key}"}
            return {
                "status": "template_info",
                "key": key,
                "label": template["label"],
                "duration": template["duration"],
                "sections": [{"name": n, "bars": b, "desc": d, "energy": e.value} for n, b, d, e in template["sections"]],
            }

        return {"error": f"Unknown template action: {action}"}

    def _cmd_help(self, parsed: Dict) -> Dict:
        return {
            "status": "help",
            "version": self.VERSION,
            "commands": {
                "compose": "/compose [genre] [mood] --theme='' --title='' --tempo=120 --texture=cinematic --archetype=the_cycle",
                "music:write": "music:write --structure=verse_chorus --genre=alternative",
                "music:produce": "music:produce --context=studio --texture=wall_of_sound",
                "music:genre": "music:genre --primary=rock --secondary=electronic --blend=25",
                "music:live": "music:live --adaptation=setlist --venue=arena",
                "track list/info/prompt": "/track list | /track info [id] | /track prompt [id]",
                "album create/sequence/info": "/album create --title='' --concept='' | /album sequence",
                "setlist build": "/setlist build --duration=3600",
                "performance": "/performance mode|mood|energy|balance|status [value]",
                "suggest": "/suggest archetype|genre|theme|next",
                "fuse": "/fuse [primary] [secondary] --blend=25",
                "template": "/template list | /template info [key]",
                "library": "/library stats | /library search --type=genre --query=rock",
                "status": "Full persona and library overview",
            },
            "archetypes": list(PrimeContributor.ARCHETYPES.keys()),
            "genres": [g.value for g in Genre if g in GENRE_PROFILES],
            "textures": [t.value for t in ProductionTexture],
        }

    def _cmd_status(self, parsed: Dict) -> Dict:
        return {
            "status": "overview",
            "persona": self.persona.to_dict(),
            "library": self.library.stats(),
            "active_album": self.active_album.to_dict() if self.active_album else None,
            "commands_executed": len(self.command_history),
        }

    # ──────────────────────────────────────────────────────
    # RESOLVERS — flexible string-to-enum mapping
    # ──────────────────────────────────────────────────────

    @staticmethod
    def _resolve_genre(s: str) -> Genre:
        s = s.lower().strip().replace("-", "_").replace(" ", "_")
        for g in Genre:
            if g.value == s or s in g.value:
                return g
        # Fuzzy match
        for g in Genre:
            if s in g.value or g.value in s:
                return g
        return Genre.ALTERNATIVE

    @staticmethod
    def _resolve_mood(s: str) -> Mood:
        s = s.lower().strip()
        for m in Mood:
            if m.value.lower() == s or s in m.value.lower():
                return m
        return Mood.INTENSE

    @staticmethod
    def _resolve_moods(s: str) -> List[Mood]:
        parts = [p.strip() for p in s.replace(",", " ").split()]
        moods = []
        for p in parts:
            for m in Mood:
                if m.value.lower() == p.lower() or p.lower() in m.value.lower():
                    moods.append(m)
                    break
        return moods if moods else [Mood.INTENSE]

    @staticmethod
    def _resolve_texture(s: str) -> Optional[ProductionTexture]:
        if not s:
            return None
        s = s.lower().strip().replace("-", "_").replace(" ", "_")
        for t in ProductionTexture:
            if t.value == s or s in t.value:
                return t
        return None


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SECTION 12: DEMO & MAIN                                        ║
# ╚══════════════════════════════════════════════════════════════════╝

def demo():
    """Demonstrate the engine producing a prompt at the level of
    the progressive metal reference composition."""

    print("=" * 70)
    print("  🎸 LUMA MUSICIAN v2.0 — Comprehensive Music Engine")
    print("=" * 70)
    print()

    engine = LumaMusician("Nova")

    # ── Demo 1: Progressive Metal composition (matching the reference) ──
    print("━" * 70)
    print("  DEMO 1: Progressive Metal Instrumental")
    print("━" * 70)
    result = engine.execute(
        '/compose progressive_metal triumphant,aggressive,evolving '
        '--theme="technology" --title="Bandwidth" '
        '--tempo=120 --tempo_end=160 --texture=cinematic '
        '--archetype=the_cycle --spoken=true'
    )
    print(result["suno_prompt"])
    print()

    # ── Demo 2: Post-rock meditation ──
    print("━" * 70)
    print("  DEMO 2: Post-Rock Meditation")
    print("━" * 70)
    result2 = engine.execute(
        '/compose post_rock melancholic,ethereal '
        '--theme="loss" --title="Residue" '
        '--tempo=70 --texture=atmospheric '
        '--archetype=the_meditation'
    )
    print(result2["suno_prompt"])
    print()

    # ── Demo 3: Music Bible commands ──
    print("━" * 70)
    print("  DEMO 3: Command System")
    print("━" * 70)

    for cmd in [
        'music:genre --primary=rock --secondary=electronic --blend=30',
        '/suggest archetype',
        '/template list',
        '/performance status',
        '/library stats',
    ]:
        print(f"\n  > {cmd}")
        r = engine.execute(cmd)
        print(f"  {json.dumps(r, indent=2, default=str)[:400]}")

    print()
    print("=" * 70)
    print("  ✨ Engine ready. Every command, every phase, every voice — live.")
    print("=" * 70)

    return engine



"""
CYBERWOLF_FENRIR — SUNO V6 PROMPT ENGINE (v3.1)
================================================
A single-file, shareable prompt builder and rule-checker for Suno Custom Mode.

WHAT IT DOES
- Checks a Style field for length, ordering, tag overload, clichés, and other rules.
- Checks Exclude Styles and Lyrics/Structure for common prompt issues.
- Reports a Prompt Integrity Score: rule compliance, NOT a prediction of song quality.
- Includes a small API you can use from another Python script.

WHAT IT DOES NOT DO
- It does not connect to Suno, generate audio, or judge whether a song sounds good.
- It cannot automatically identify every artist name. Optional artist-name checking
  requires you to provide the names you want checked.
- Its language rules and slider suggestions are heuristics to test, not universal laws.

QUICK START
1. Install Python 3.10+ from https://www.python.org/ if needed.
2. Save this file as cyberwolf_fenrir_suno_v6_prompt_engine_v3_1.py
3. Run: python cyberwolf_fenrir_suno_v6_prompt_engine_v3.py --demo
4. For a custom prompt, open Python in the same folder and use the example below.

MINIMAL EXAMPLE
    from cyberwolf_fenrir_suno_v6_prompt_engine_v3_1 import review, SunoSettings
    style = "Alternative rock, 110 BPM, gritty low male vocal, ..."
    exclude = "choir, acoustic guitar"
    lyrics = "[Verse 1]\n...\n\n[Outro]\n(full stop, the track ends)\n[End]"
    issues = review(style, exclude, lyrics, SunoSettings())
    print("Prompt integrity:", prompt_integrity_score(issues), "/100")
    print(coach_report(issues))

BUILD PRINCIPLES
- Style order: Genre/Tempo → Vocals → Instrumentation/Rhythm → Arrangement → Production → Ending.
- Keep Style under 1,000 characters; aim for 600–850 as a working heuristic.
- Put unwanted sounds in Exclude Styles, not negative wording in Style.
- Use bracketed section headers; unbracketed lyric text is treated as sung.
- Make the outro explicitly terminal and end with [End].
- Change one variable at a time when testing prompt advice.

EXPERIMENT NOTE
The accompanying A/B protocol from the original kit can be recreated by testing one
prompt variable at a time, keeping other settings constant, and rating blind Suno renders.
Do not claim a musical improvement from the score alone. Actual audio testing is required.

This is an independent community tool, not an official Suno product or endorsement.
"""

"""
Cyberwolf_Fenrir Suno V6 Prompt Engine  (v3.1: Builder + Skill Coach)
====================================================================
Structured prompt builder AND teaching linter for Suno v6
(released September 2026). Built for people who are new to Suno.

It does two jobs:
  1. BUILD  - assembles the three Custom Mode fields (Style, Exclude Styles,
              Lyrics) plus recommended slider settings, in the correct order.
  2. COACH  - reviews any prompt (one built here OR one pasted in raw) against
              the rules below and explains every problem: what is wrong, why it
              matters, and how to fix it. Each review ends with a readiness score
              and one suggested next experiment so the user's skills improve.

THE RULES THIS ENGINE ENFORCES
------------------------------
Step 1 - Style field (Global Sonic Brief)
  - Hard limit 1,000 characters.
  - Suno weighs the first 20-30 words the heaviest: front-load the crucial
    info (genre and vocal identity) into the first ~25 words.
  - Exact order: Genre/Tempo -> Vocals -> Instrumentation/Rhythm ->
    Arrangement -> Production -> Ending.
  - Roles over adjectives: describe what instruments DO.
  - No cliches ("epic", "emotional", "banger", "fire"); use concrete sonic
    descriptors. Never use real artist names.
  - Tag density: max 2 genres, 5 instruments, 2 moods. (Raised
    from 3 to 5 on 2026-10-30, at Jay's request: conductor
    staging needs up to 5 instruments with roles in Style.)
  - v6 follows the Style field more literally than earlier models.

Step 2 - Exclude Styles field (Negative Constraints)
  - Never put negatives inside Style; they live only in Exclude Styles.
  - Instrumental tracks must hard-exclude voice terms: "vocals", "singing",
    "choir", "whispering".

Step 3 - Lyrics & Structure (Performance Layer)
  - Hard limit 3,000-5,000 characters (5,000 max; under 3,000 is the safe zone).
  - Anything unbracketed is treated as potential vocals.
  - [Section Headers] carry song parts + broad production intent,
    e.g. [Verse 1], [Chorus - massive wall of sound].
  - (parentheticals) right after a header carry delivery and foley:
    (foley: ...), (vocal: ...), (instrumental: ...).
  - Instrumental note protection: wrap note names (A, C#) in parentheses or
    the engine will sing the letters.
  - Lyrical rhythm: avoid generic AABB rhyme and same-length lines; use
    asymmetric lines, punchy 3-4 syllable phrases, visceral verbs.
  - The Vacuum Drop (exact phrasing):
        [Breakdown]
        (no vocals)
        (instrumental: music stops completely, absolute dead silence)
        (foley: a single slow exhale)
  - The Ending: the literal last line must be [End]. An [Outro] must contain
    explicit terminal language like "full stop, the track ends".

Step 4 - Sliders & Settings (Engine Controls)
  - Variety 0 while testing/iterating; above 30 on v6 reduces control.
  - Style Influence 70-85, Weirdness 20-40 for most commercial genres.
  - Max Mode ON for higher-quality renders.
  - Carrier Law (Booth Mode): spoken-word pieces or tracks with absolute
    silence need an ambient carrier (sub-bass hum, vinyl crackle) because the
    engine cannot render true silence.
  - Three models: v6 (precise), v6-wild (exploratory), v6-mini (fast/free).
"""


import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ──────────────────────────────────────────────────────────────
# Rule vocabulary (edit these lists to tune the coach)
# ──────────────────────────────────────────────────────────────

STYLE_LIMIT = 1000
STYLE_SOFT_LIMIT = 850
LYRICS_LIMIT = 5000
LYRICS_SAFE_LIMIT = 3000
FRONT_LOAD_WORDS = 25
MAX_GENRES, MAX_INSTRUMENTS, MAX_MOODS = 2, 5, 2

CLICHES = ["epic", "emotional", "banger", "fire", "catchy", "vibes", "amazing",
           "beautiful", "awesome", "hype"]

NEGATIVE_WORDS = re.compile(r"\b(no|not|without|avoid|never|don't|dont|zero|minus|less)\b", re.I)

ARTIST_PHRASES = re.compile(r"\b(in the style of|sounds? like|inspired by|a la|à la|similar to|reminiscent of)\b", re.I)

VOCAL_IDENTITY = ["male", "female", "voice", "vocal", "vocals", "singer", "choir", "rapper",
                  "baritone", "tenor", "soprano", "alto", "falsetto", "duet", "narrator",
                  "spoken", "instrumental"]

INSTRUMENTAL_EXCLUDES = ["vocals", "singing", "choir", "whispering"]

CARRIER_TERMS = ["hum", "drone", "crackle", "hiss", "room tone", "tape noise", "static",
                 "noise floor", "rain", "wind", "rumble"]

SILENCE_TERMS = ["silence", "stops completely", "music stops", "dead air", "drops out completely"]

TERMINAL_TERMS = ["track ends", "full stop", "song ends", "hard stop", "fade to nothing"]

INSTRUMENTS = ["guitar", "bass", "drums", "piano", "synth", "synthesizer", "accordion", "cello",
               "violin", "viola", "strings", "organ", "trumpet", "horns", "saxophone", "sax",
               "flute", "harp", "banjo", "mandolin", "fiddle", "percussion", "808", "pads",
               "bells", "marimba", "ukulele", "clarinet", "tuba", "trombone", "harmonica",
               "sitar", "koto", "taiko", "timpani", "glockenspiel", "rhodes", "keys",
               "theremin", "bagpipes", "didgeridoo", "oboe", "bassoon", "tabla", "kalimba"]

MOODS = ["dark", "sad", "happy", "melancholic", "melancholy", "haunting", "dreamy", "aggressive",
         "uplifting", "nostalgic", "hopeful", "eerie", "ominous", "romantic", "angry", "peaceful",
         "mournful", "tense", "euphoric", "somber", "sombre", "menacing", "bittersweet",
         "triumphant", "playful", "terrifying", "lonely", "desperate", "chill", "moody"]

NOTE_NAME = re.compile(r"(?<![\w(])([A-G](?:#|b)?(?:m|maj|min|7|sus|dim)?)(?![\w)])")

LEVEL_COST = {"ERROR": 25, "WARN": 8, "TIP": 2, "FIXED": 0}


# ──────────────────────────────────────────────────────────────
# Coaching issue
# ──────────────────────────────────────────────────────────────

@dataclass
class Issue:
    level: str      # ERROR (breaks the render) | WARN (hurts results) | TIP (skill growth) | FIXED (auto-corrected)
    area: str       # Style | Exclude | Lyrics | Settings
    message: str    # what is wrong
    why: str        # why it matters (the lesson)
    fix: str        # what to do instead

    def render(self) -> str:
        icon = {"ERROR": "✖", "WARN": "⚠", "TIP": "➜", "FIXED": "✔"}[self.level]
        return (f"{icon} [{self.level} · {self.area}] {self.message}\n"
                f"    Why: {self.why}\n"
                f"    Fix: {self.fix}")


# ──────────────────────────────────────────────────────────────
# Data classes
# ──────────────────────────────────────────────────────────────

@dataclass
class SunoStyle:
    """
    Layered Style builder. Fields are joined in the mandatory order:
    Genre/Tempo -> Vocals -> Instrumentation/Rhythm -> Arrangement -> Production -> Ending
    """
    genre: str                  # max 2 genres, e.g. "maritime doom sea shanty, deep-sea nautical horror"
    tempo: str = ""             # e.g. "52 BPM, slow dragging 3/4 waltz feel"
    vocals: str = ""            # vocal identity + delivery; for instrumentals write "instrumental"
    instrumentation: str = ""   # what each instrument DOES (max 3 instruments)
    arrangement: str = ""       # how sections build, dynamics
    production: str = ""        # mix character, space, texture, carrier
    ending: str = ""            # how the track finishes

    def build(self) -> str:
        parts = [self.genre, self.tempo, self.vocals, self.instrumentation,
                 self.arrangement, self.production, self.ending]
        # Period-separated sentences parse more cleanly in v6
        return ". ".join(p.strip().rstrip(".") for p in parts if p and p.strip()) + "."


@dataclass
class LyricBlock:
    """
    One song section: [Header] then parenthetical cues, then performable lines.
    Cue order is configurable so special blocks (e.g. the Vacuum Drop) keep exact phrasing.
    """
    header: str                             # "Verse 1", "Chorus — massive wall of sound"
    lyrics: List[str] = field(default_factory=list)
    direction: Optional[str] = None         # free-form cue: "(no vocals)"
    vocal: Optional[str] = None             # "(vocal: male, dry close-mic, whispering)"
    foley: Optional[str] = None             # "(foley: heavy rain, floorboards creaking)"
    instrumental: Optional[str] = None      # "(instrumental: lone acoustic guitar)"
    cue_order: List[str] = field(default_factory=lambda: ["direction", "vocal", "foley", "instrumental"])

    def build(self) -> str:
        lines = [f"[{self.header}]"]
        for cue in self.cue_order:
            value = getattr(self, cue)
            if not value:
                continue
            lines.append(f"({value})" if cue == "direction" else f"({cue}: {value})")
        lines.extend(self.lyrics)
        return "\n".join(lines)


@dataclass
class SunoSettings:
    """Recommended UI settings for v6 Custom Mode."""
    model: str = "v6"               # "v6" | "v6-wild" | "v6-mini"
    variety: int = 0                # 0 = full control while iterating
    style_influence: int = 75       # 70-85 typical
    weirdness: int = 25             # 20-40 for most commercial genres
    max_mode: bool = True           # higher quality renders
    exclude: List[str] = field(default_factory=list)

    def exclude_string(self) -> str:
        return ", ".join(self.exclude)


# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────

def _has_word(text: str, word: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text, re.I) is not None


def _count_terms(text: str, vocab: List[str]) -> List[str]:
    return [w for w in vocab if _has_word(text, w)]


_ENERGY_ORDER = {"whisper": 0, "subdued": 1, "moderate": 2, "high": 3, "extreme": 4}
_ENERGY_WORDS = {0: "near-silent", 1: "sparse", 2: "steady", 3: "driving", 4: "full-force"}


def _energy_arc_text(phases) -> str:
    """Describe a phase list's energy arc in plain Style words.

    Example: "arrangement builds from sparse to full-force, then settles
    back to steady". Returns "" when there is no usable energy data.
    """
    levels = []
    for phase in phases or []:
        energy = getattr(phase, "energy", None)
        value = getattr(energy, "value", energy)
        if isinstance(value, str) and value in _ENERGY_ORDER:
            levels.append(_ENERGY_ORDER[value])
    if not levels:
        return ""
    start, peak, end = levels[0], max(levels), levels[-1]
    if peak == start == end:
        return f"arrangement stays {_ENERGY_WORDS[start]} throughout"
    text = f"arrangement builds from {_ENERGY_WORDS[start]} to {_ENERGY_WORDS[peak]}"
    if end < peak:
        text += f", then settles back to {_ENERGY_WORDS[end]}"
    return text


# Silent-suffix rules shared by both syllable counters. Vowel-group
# counting overcounts "-es" plurals ("gloves", "lines") and "-ed" past
# tenses ("laughed", "fixed"); these drop the extra group.
_ED_KEEP = {"naked", "sacred", "wicked", "beloved", "learned", "crooked",
            "ragged", "jagged", "rugged", "wretched", "hundred", "kindred",
            "blessed", "cursed", "aged", "winged", "dogged"}


def _silent_suffix_adjust(word: str, n: int) -> int:
    # "couldn't", "didn't", "isn't" say the n't as its own syllable;
    # "don't", "can't", "won't" do not (their stem ends in a vowel).
    word = word.replace("’", "'")
    if word.endswith("n't") and len(word) > 3 and word[-4] not in "aeiouy'":
        return n + 1
    if n <= 1:
        return n
    if word.endswith("ed") and not word.endswith(("ted", "ded")) and word not in _ED_KEEP:
        return n - 1
    if word.endswith("es") and not word.endswith(("ses", "xes", "zes", "ches", "shes",
                                                   "ces", "ges", "ies", "ees")):
        return n - 1
    return n


def _syllables(line: str) -> int:
    total = 0
    for word in re.findall(r"[a-zA-Z']+", line.lower()):
        groups = re.findall(r"[aeiouy]+", word)
        n = len(groups)
        if word.endswith("e") and n > 1 and not word.endswith(("le", "ee")):
            n -= 1
        n = _silent_suffix_adjust(word.strip("'"), n)
        total += max(1, n)
    return total


def _rime(line: str) -> str:
    words = re.findall(r"[a-zA-Z']+", line.lower())
    return words[-1][-2:] if words else ""


def _is_cue(line: str) -> bool:
    s = line.strip()
    return (s.startswith("[") and s.endswith("]")) or (s.startswith("(") and s.endswith(")"))


_COMMAND_TAG_RE = re.compile(
    r"^(vocal|vocals|voice|lead vocal|backing vocals?|sound effect|nature sound|foley|mood|"
    r"pause|energy|dynamics|harmony|instrumental|instruments)\s*\d*\s*:"
    r"|\b(enter|enters|drop out|drops out|cut out|cuts out)\b|^all instruments\b",
    re.I)


def _is_command_tag(inner: str) -> bool:
    """True for a bracket that directs a section rather than starting one.

    [Vocal: ...], [Sound effect: ...], [Instrumental: ...], and conductor
    commands such as [Cellos enter, low drone] belong to the section
    above them. [Instrumental], [Guitar Solo], [Drop 1] stay headers.
    """
    return bool(_COMMAND_TAG_RE.search(inner.strip()))


def _split_sections(lyrics: str) -> List[Dict]:
    sections, current = [], None
    for raw in lyrics.splitlines():
        line = raw.strip()
        if not line:
            continue
        if (line.startswith("[") and line.endswith("]") and current is not None
                and _is_command_tag(line[1:-1])):
            current["cues"].append(line)
            continue
        if line.startswith("[") and line.endswith("]"):
            current = {"header": line[1:-1], "cues": [], "lines": []}
            sections.append(current)
        elif current is None:
            current = {"header": "(no header)", "cues": [], "lines": []}
            sections.append(current)
            (current["cues"] if _is_cue(line) else current["lines"]).append(line)
        else:
            (current["cues"] if _is_cue(line) else current["lines"]).append(line)
    return sections


# ──────────────────────────────────────────────────────────────
# The Coach (works on raw strings, so it can review ANY prompt)
# ──────────────────────────────────────────────────────────────

def review(style: str, exclude: str, lyrics: str, settings: Optional[SunoSettings] = None,
           instrumental: bool = False, spoken_word: bool = False,
           artist_names: Optional[List[str]] = None) -> List[Issue]:
    """Review a complete Suno prompt and return coaching issues."""
    issues: List[Issue] = []
    add = lambda *a: issues.append(Issue(*a))
    style_l = style.lower()
    exclude_items = [e.strip().lower() for e in exclude.split(",") if e.strip()]

    # ── STEP 1: STYLE ────────────────────────────────────────
    if not style.strip():
        add("ERROR", "Style", "Style field is empty.",
            "The Style field is the global blueprint; without it Suno guesses everything.",
            "Write Genre/Tempo -> Vocals -> Instrumentation -> Arrangement -> Production -> Ending.")
    else:
        n = len(style)
        if n > STYLE_LIMIT:
            add("ERROR", "Style", f"Style is {n} characters (hard limit {STYLE_LIMIT}).",
                "Suno cuts or rejects anything past the limit, so your ending/production notes are lost first.",
                "Cut adjectives, merge sentences, keep only what instruments and voices DO.")
        elif n > STYLE_SOFT_LIMIT:
            add("WARN", "Style", f"Style is {n} characters, close to the {STYLE_LIMIT} limit.",
                "Long Style fields dilute the words that matter most.",
                "Trim toward 600-850 characters; every word should change the sound.")

        first_words = " ".join(style.split()[:FRONT_LOAD_WORDS])
        if not _count_terms(first_words, VOCAL_IDENTITY):
            add("WARN", "Style", f"No vocal identity in the first {FRONT_LOAD_WORDS} words.",
                "Suno weighs the first 20-30 words the heaviest. If the voice is described late, it gets ignored.",
                "Put genre + tempo first, then the voice (e.g. 'deep raspy male baritone') immediately after."
                if not instrumental else
                "Say 'instrumental' inside the first sentence so the engine commits to no voice.")

        for word in CLICHES:
            if _has_word(style, word):
                add("WARN", "Style", f"Cliché tag '{word}'.",
                    "Generic hype words carry no sonic information; v6 averages them into a generic track.",
                    f"Replace '{word}' with something you could hear: an instrument role, a texture, a dynamic move.")

        if ARTIST_PHRASES.search(style):
            add("ERROR", "Style", "Possible artist reference ('in the style of', 'sounds like'...).",
                "Real artist names are not allowed and are typically ignored or rejected.",
                "Describe the sound itself: era, instruments, vocal texture, production style.")

        # Optional explicit denylist. The engine deliberately does NOT pretend it can
        # identify every real artist name without an external database.
        if artist_names:
            hits = [name for name in artist_names if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", style, re.I)]
            if hits:
                add("ERROR", "Style", f"Artist name(s) detected: {', '.join(hits)}.",
                    "Artist-name detection is only reliable when the names are supplied explicitly.",
                    "Translate the reference into concrete vocal, instrumentation, arrangement and production descriptors.")

        neg = NEGATIVE_WORDS.findall(style)
        if neg:
            add("WARN", "Style", f"Negative wording inside Style: {', '.join(sorted(set(w.lower() for w in neg)))}.",
                "Writing 'no piano' puts the word 'piano' in front of the engine and can summon it.",
                "Move the thing you don't want into Exclude Styles and rephrase Style positively "
                "(e.g. 'no bright high end' -> 'dark muffled top end').")

        # Heuristic genre check: inspect only the opening comma-separated phrases
        # before tempo, vocal identity, or instrument/action language appears. The
        # earlier implementation counted every comma-delimited clause in the first
        # sentence (including production instructions) as a separate genre.
        first_sentence = style.split(".")[0]
        opening_parts = [part.strip() for part in first_sentence.split(",") if part.strip()]
        genre_parts = []
        boundary_terms = set(VOCAL_IDENTITY) | set(INSTRUMENTS)
        for part in opening_parts:
            if re.search(r"\b\d+(?:\.\d+)?\s*(?:bpm|beats per minute)\b|\btempo\b", part, re.I):
                break
            words = re.findall(r"[a-zA-Z]+(?:-[a-zA-Z]+)?", part.lower())
            if any(word in boundary_terms for word in words):
                break
            # Don't treat a clause that is clearly an action/production instruction
            # as a genre label. These are conservative cues, not a genre database.
            if re.search(r"\b(drives?|locks?|plays?|carries?|opens?|builds?|mix|production|vocal|guitar|bass|drums|piano|synth|voice|singer)\b", part, re.I):
                break
            genre_parts.append(part)
        if len(genre_parts) > MAX_GENRES:
            add("WARN", "Style", f"More than {MAX_GENRES} possible genre phrases appear before the first tempo/vocal/instrument cue.",
                "Several genre labels can blur the target sound. This is a conservative text heuristic, not a musical classification.",
                "Keep one core genre and at most one modifier genre at the start of Style.")

        instruments = _count_terms(re.sub(r"sub-bass", "", style, flags=re.I), INSTRUMENTS)
        if len(instruments) > MAX_INSTRUMENTS:
            add("WARN", "Style", f"About {len(instruments)} instruments named ({', '.join(instruments)}); max {MAX_INSTRUMENTS}.",
                "Every extra instrument competes for the mix; the engine drops some at random.",
                "Keep the 5 that define the song and describe their roles in detail.")

        moods = _count_terms(style, MOODS)
        if len(moods) > MAX_MOODS:
            add("TIP", "Style", f"About {len(moods)} mood words ({', '.join(moods)}); max {MAX_MOODS}.",
                "Mood words are weak signals; the music should create the mood.",
                "Keep 2 moods and turn the rest into concrete sound choices.")

        def _listy(sentence: str) -> bool:
            items = [i for i in sentence.split(",") if i.strip()]
            return len(items) >= 4 and sum(len(i.split()) for i in items) / len(items) <= 2.2
        adjective_heavy = [s for s in style.split(".") if _listy(s)]
        if adjective_heavy:
            add("TIP", "Style", "A sentence reads like a long adjective list.",
                "Roles over adjectives: v6 responds to what instruments DO and how parts relate.",
                "Rewrite as actions: 'cello groans under the surface' instead of 'dark, deep, moody, heavy cello'.")

    # ── STEP 2: EXCLUDE ──────────────────────────────────────
    if not exclude_items:
        add("TIP", "Exclude", "Exclude Styles is empty.",
            "Exclude is the only safe place for negatives; it keeps unwanted sounds out without naming them in Style.",
            "List 4-8 things you never want to hear (e.g. 'autotune, cheerful, piano').")
    for item in exclude_items:
        if re.match(r"(no|not|without)\s", item):
            add("TIP", "Exclude", f"Exclude item '{item}' is phrased as a negative.",
                "The field is already negative; 'no piano' here can read as a double negative.",
                "Write just '" + re.sub(r"^(no|not|without)\s+", "", item) + "'.")
        if style and _has_word(style, item):
            add("WARN", "Exclude", f"'{item}' is excluded but also appears in Style.",
                "Contradictory instructions make results unpredictable.",
                "Remove it from one field.")
    if instrumental:
        missing = [t for t in INSTRUMENTAL_EXCLUDES if t not in exclude_items]
        if missing:
            add("ERROR", "Exclude", f"Instrumental track is missing voice excludes: {', '.join(missing)}.",
                "Without hard-excluding voice terms, Suno often adds humming, choirs or phantom vocals.",
                "Add: vocals, singing, choir, whispering.")

    # ── STEP 3: LYRICS ───────────────────────────────────────
    sections = _split_sections(lyrics)
    n = len(lyrics)
    if n > LYRICS_LIMIT:
        add("ERROR", "Lyrics", f"Lyrics are {n} characters (hard limit {LYRICS_LIMIT}).",
            "Text beyond the limit is dropped, usually the ending.",
            "Cut repeated choruses or shorten verses.")
    elif n > LYRICS_SAFE_LIMIT:
        add("TIP", "Lyrics", f"Lyrics are {n} characters (safe zone is under {LYRICS_SAFE_LIMIT}).",
            "The lyrics limit is quoted between 3,000 and 5,000; long lyrics risk rushed delivery or cut-offs.",
            "Trim to the strongest sections.")

    non_empty = [l.strip() for l in lyrics.splitlines() if l.strip()]
    if not non_empty or non_empty[-1] != "[End]":
        add("ERROR", "Lyrics", "The last line is not [End].",
            "Without [End], Suno tends to loop, ramble or keep generating past your ending.",
            "Make the literal last line of the Lyrics field: [End]")

    for sec in sections:
        header, cues, lines = sec["header"], sec["cues"], sec["lines"]
        blob = " ".join(cues + lines).lower()

        if header == "(no header)":
            add("WARN", "Lyrics", "Text before the first [Section Header].",
                "Unbracketed text is treated as vocals, and without a header Suno can't place it in the song.",
                "Start the Lyrics field with a header like [Intro] or [Verse 1].")

        if header.lower().startswith("outro") and not any(t in blob for t in TERMINAL_TERMS):
            add("WARN", "Lyrics", "[Outro] has no terminal language.",
                "An outro alone doesn't tell Suno to stop; it often keeps going.",
                "Add a cue like (instrumental: ..., full stop, the track ends).")

        for l in lines:
            if re.fullmatch(r"(verse|chorus|bridge|intro|outro|hook|pre-chorus|breakdown)\s*\d*:?", l, re.I):
                add("WARN", "Lyrics", f"'{l}' looks like a header but isn't in [brackets].",
                    "Unbracketed text is sung; Suno will literally sing the word.",
                    f"Write it as [{l.rstrip(':')}].")

        if instrumental and lines:
            add("ERROR", "Lyrics", f"[{header}] has unbracketed text in an instrumental track: '{lines[0][:40]}'.",
                "Anything not in [ ] or ( ) is treated as vocals; it will be sung.",
                "Wrap directions in (parentheses) or delete the lines.")
        if instrumental:
            for text in [header] + lines:
                notes = NOTE_NAME.findall(text)
                if notes:
                    add("WARN", "Lyrics", f"Possible note names outside parentheses in '{text[:40]}': {', '.join(notes)}.",
                        "Bare note letters get sung as letters.",
                        "Wrap notes in parentheses, e.g. (instrumental: cello holds a low (C#)).")

        header_like = r"(verse|chorus|bridge|intro|outro|hook|pre-chorus|breakdown)\s*\d*:?"
        sung = [l for l in lines if not _is_cue(l) and not re.fullmatch(header_like, l, re.I)]
        if len(sung) >= 4 and not instrumental:
            syl = [_syllables(l) for l in sung]
            if max(syl) - min(syl) <= 2:
                add("TIP", "Lyrics", f"[{header}] lines are all about the same length ({min(syl)}-{max(syl)} syllables).",
                    "Even line lengths push Suno into a predictable, robotic sing-song cadence.",
                    "Mix long lines with punchy 3-4 syllable fragments. Use visceral verbs. "
                    "Then repeat that same pattern in the matching verse, so the melody can repeat.")
            r = [_rime(l) for l in sung[:4]]
            if r[0] and r[0] == r[1] and r[2] == r[3]:
                add("TIP", "Lyrics", f"[{header}] opens with an AABB rhyme pattern.",
                    "AABB is the most common AI-lyric pattern and produces generic phrasing.",
                    "Break the rhyme: internal rhymes, slant rhymes, or unrhymed punch lines.")

        if any(t in blob for t in SILENCE_TERMS) and header.lower().startswith("breakdown"):
            if "(no vocals)" not in [c.lower() for c in cues]:
                add("TIP", "Lyrics", f"[{header}] has silence but no (no vocals) cue.",
                    "The Vacuum Drop works best with the exact phrasing.",
                    "Use: [Breakdown] / (no vocals) / (instrumental: music stops completely, absolute dead silence) / (foley: a single slow exhale)")

    # ── STEP 4: CARRIER LAW ──────────────────────────────────
    has_silence = any(t in (lyrics + " " + style).lower() for t in SILENCE_TERMS)
    if (has_silence or spoken_word) and not _count_terms(style_l, CARRIER_TERMS):
        reason = "spoken-word piece" if spoken_word else "track with absolute silence"
        add("WARN", "Style", f"Carrier Law: {reason} with no ambient carrier.",
            "Suno cannot render true silence; it fills the gap with artifacts or random music.",
            "Add a carrier to Style, e.g. 'faint sub-bass hum carries underneath the entire track' or 'vinyl crackle throughout'.")

    # ── STEP 4: SETTINGS ─────────────────────────────────────
    if settings:
        if settings.model not in ("v6", "v6-wild", "v6-mini"):
            add("ERROR", "Settings", f"Unknown model '{settings.model}'.",
                "Only v6, v6-wild and v6-mini exist in this generation.",
                "Use v6 for precision, v6-wild to explore, v6-mini for fast/free drafts.")
        if settings.variety > 30 and settings.model == "v6":
            add("WARN", "Settings", f"Variety is {settings.variety} on v6.",
                "Above 30, v6 starts ignoring your prompt architecture.",
                "Set Variety to 0 while testing; raise it only when you want surprises.")
        elif settings.variety > 0:
            add("TIP", "Settings", f"Variety is {settings.variety}.",
                "Any variety makes it harder to tell whether your prompt change or randomness caused a difference.",
                "Use 0 while iterating.")
        if not 70 <= settings.style_influence <= 85:
            add("TIP", "Settings", f"Style Influence is {settings.style_influence} (typical 70-85).",
                "Too low and Suno drifts from your Style; too high and it can sound stiff.",
                "Start at 75-80.")
        if not 20 <= settings.weirdness <= 40:
            add("TIP", "Settings", f"Weirdness is {settings.weirdness} (typical 20-40 for commercial genres).",
                "Weirdness controls how far Suno strays from conventional choices.",
                "Use 20-40 unless you are deliberately experimenting.")
        if not settings.max_mode:
            add("TIP", "Settings", "Max Mode is OFF.",
                "Max Mode gives higher-quality renders when available.",
                "Turn Max Mode ON for keepers.")

    return issues


def prompt_integrity_score(issues: List[Issue]) -> int:
    """Rule-compliance score, not a prediction of musical quality."""
    return max(0, 100 - sum(LEVEL_COST[i.level] for i in issues))


def readiness_score(issues: List[Issue]) -> int:
    """Backward-compatible alias for prompt_integrity_score."""
    return prompt_integrity_score(issues)


def next_experiment(issues: List[Issue]) -> str:
    real = [i for i in issues if i.level in ("ERROR", "WARN")]
    if real:
        return f"Fix this first, re-render, and compare: {real[0].fix}"
    return ("Clean prompt. Train your ear with a controlled test: keep Variety 0, render twice, "
            "then change ONE thing (a single instrument role or one slider by 10) and render twice more. "
            "Write down what changed. One variable at a time is how you learn what Suno listens to.")


def coach_report(issues: List[Issue]) -> str:
    out = [f"Prompt integrity score: {prompt_integrity_score(issues)}/100 (not a musical-quality prediction)"]
    order = ["ERROR", "WARN", "FIXED", "TIP"]
    labels = {"ERROR": "Must fix (will break the render)", "WARN": "Should fix (hurts results)",
              "FIXED": "Auto-fixed by the engine (learn why)", "TIP": "Skill tips"}
    for level in order:
        group = [i for i in issues if i.level == level]
        if group:
            out.append(f"\n{labels[level]}:")
            out.extend(i.render() for i in group)
    if not issues:
        out.append("No issues found.")
    out.append(f"\nNext experiment: {next_experiment(issues)}")
    return "\n".join(out)


# ──────────────────────────────────────────────────────────────
# Main engine
# ──────────────────────────────────────────────────────────────

class SunoPromptEngine:
    """Builds production-ready Suno v6 prompts and coaches the user on them."""

    STYLE_LIMIT = STYLE_LIMIT
    LYRICS_LIMIT = LYRICS_LIMIT

    def __init__(self, title: str):
        self.title = title
        self.style: Optional[SunoStyle] = None
        self.blocks: List[LyricBlock] = []
        self.settings = SunoSettings()
        self.notes = ""
        self.instrumental = False
        self.spoken_word = False

    # ── Style ─────────────────────────────────────────────────
    def set_style(self, genre: str, tempo: str = "", vocals: str = "", instrumentation: str = "",
                  arrangement: str = "", production: str = "", ending: str = ""):
        self.style = SunoStyle(genre, tempo, vocals, instrumentation, arrangement, production, ending)

    # ── Track type ────────────────────────────────────────────
    def set_instrumental(self, on: bool = True):
        """Instrumental mode: auto-adds the mandatory voice excludes."""
        self.instrumental = on
        if on:
            for term in INSTRUMENTAL_EXCLUDES:
                if term not in self.settings.exclude:
                    self.settings.exclude.append(term)

    def set_spoken_word(self, on: bool = True):
        """Booth Mode: spoken word triggers the Carrier Law check."""
        self.spoken_word = on

    # ── Lyrics blocks ─────────────────────────────────────────
    def add_block(self, header: str, lyrics: Optional[List[str]] = None, direction: Optional[str] = None,
                  vocal: Optional[str] = None, foley: Optional[str] = None,
                  instrumental: Optional[str] = None):
        self.blocks.append(LyricBlock(header, lyrics or [], direction, vocal, foley, instrumental))

    def add_vacuum_drop(self):
        """The Vacuum Drop: exact phrasing for maximum tension."""
        self.blocks.append(LyricBlock(
            header="Breakdown",
            direction="no vocals",
            instrumental="music stops completely, absolute dead silence",
            foley="a single slow exhale",
            cue_order=["direction", "instrumental", "foley"],
        ))

    @staticmethod
    def protect_notes(*notes: str) -> str:
        """Wrap note names so they are not sung: protect_notes('A', 'C#') -> '(A) (C#)'."""
        return " ".join(f"({n})" for n in notes)

    # ── Settings helpers ──────────────────────────────────────
    def set_model(self, model: str):
        if model not in ("v6", "v6-wild", "v6-mini"):
            raise ValueError("model must be 'v6', 'v6-wild', or 'v6-mini'")
        self.settings.model = model

    def set_variety(self, value: int):
        self.settings.variety = max(0, min(100, value))

    def set_exclude(self, items: List[str]):
        self.settings.exclude = [i.strip() for i in items if i.strip()]
        if self.instrumental:
            self.set_instrumental(True)

    def add_exclude(self, *items: str):
        self.settings.exclude.extend(i.strip() for i in items if i.strip())

    def set_notes(self, notes: str):
        self.notes = notes.strip()

    # ── Assembly (with teaching auto-fixes) ───────────────────
    def _assemble_lyrics(self) -> Tuple[str, List[Issue]]:
        fixes: List[Issue] = []
        parts = []
        for b in self.blocks:
            if b.header.strip().lower() == "end":
                continue
            text = b.build()
            if b.header.lower().startswith("outro") and not any(t in text.lower() for t in TERMINAL_TERMS):
                text += "\n(full stop, the track ends)"
                fixes.append(Issue("FIXED", "Lyrics", "Added '(full stop, the track ends)' to [Outro].",
                                   "An [Outro] needs explicit terminal language or Suno keeps going.",
                                   "Write terminal language into your outros yourself next time."))
            parts.append(text)
        parts.append("[End]")
        return "\n\n".join(parts), fixes

    def _lyrics_for_output(self):
        lyrics, fixes = self._assemble_lyrics()
        if getattr(self, "cue_style", "paren") == "bracket":
            lyrics = convert_cues_to_brackets(lyrics)
        return lyrics, fixes

    def generate_paste_ready(self) -> Dict[str, str]:
        """The three fields, ready to paste into Suno Custom Mode."""
        lyrics, _ = self._lyrics_for_output()
        return {
            "style": self.style.build() if self.style else "",
            "exclude": self.settings.exclude_string(),
            "lyrics": lyrics,
        }

    def validate(self) -> List[Issue]:
        lyrics, fixes = self._lyrics_for_output()
        fields = self.generate_paste_ready()
        return fixes + review(fields["style"], fields["exclude"], lyrics, self.settings,
                              self.instrumental, self.spoken_word)

    # ── Output ────────────────────────────────────────────────
    def generate_text(self, include_settings: bool = True, include_coach: bool = True) -> str:
        f = self.generate_paste_ready()
        rule = lambda t: f"── {t} " + "─" * max(4, 74 - len(t))
        lines = [f"╔{'═' * 78}╗",
                 f"║  CYBERWOLF_FENRIR SUNO V6 PROMPT ENGINE · {self.title}",
                 f"╚{'═' * 78}╝", ""]

        lines += [rule("STYLE (paste into Style of Music field)"),
                  f["style"] or "(no style set)",
                  f"[{len(f['style'])} / {STYLE_LIMIT} characters]", ""]
        lines += [rule("EXCLUDE STYLES (paste into Exclude field)"), f["exclude"] or "(none)", ""]
        lines += [rule("LYRICS (paste into Lyrics field)"), f["lyrics"],
                  f"[{len(f['lyrics'])} / {LYRICS_LIMIT} characters]", ""]

        if include_settings:
            s = self.settings
            lines += [rule("RECOMMENDED SETTINGS"),
                      f"Model          : {s.model}",
                      f"Variety        : {s.variety}   (0 = full control)",
                      f"Style Influence: {s.style_influence}   (70-85 typical)",
                      f"Weirdness      : {s.weirdness}   (20-40 typical)",
                      f"Max Mode       : {'ON' if s.max_mode else 'OFF'}", ""]
        if self.notes:
            lines += [rule("CREATIVE NOTES"), self.notes, ""]
        if include_coach:
            lines += [rule("SKILL COACH"), coach_report(self.validate()), ""]
        return "\n".join(lines)

    def export_file(self, output_dir: str = "./suno_prompts") -> str:
        path = Path(output_dir)
        path.mkdir(parents=True, exist_ok=True)
        file_path = path / f"{self.title.replace(' ', '_').lower()}_v6.txt"
        file_path.write_text(self.generate_text(), encoding="utf-8")
        print(f"Exported → {file_path}")
        return str(file_path)

    def summary(self) -> str:
        f = self.generate_paste_ready()
        issues = self.validate()
        return (f"Title     : {self.title}\n"
                f"Model     : {self.settings.model}\n"
                f"Type      : {'instrumental' if self.instrumental else 'spoken word' if self.spoken_word else 'vocal'}\n"
                f"Style     : {len(f['style'])}/{STYLE_LIMIT} chars\n"
                f"Lyrics    : {len(f['lyrics'])}/{LYRICS_LIMIT} chars\n"
                f"Blocks    : {len(self.blocks)} (+ [End])\n"
                f"Exclude   : {len(self.settings.exclude)} items\n"
                f"Readiness : {readiness_score(issues)}/100")


# ──────────────────────────────────────────────────────────────
# Example: "The Sunken Bell" built to every rule
# ──────────────────────────────────────────────────────────────


# ╔══════════════════════════════════════════════════════════════════╗
# ║  BRIDGE: LUMA -> FENRIR (new code, written for this combined file) ║
# ╚══════════════════════════════════════════════════════════════════╝
#
# What this bridge does, and what it deliberately does NOT do:
#
#   Luma generates a phase-based Composition. Fenrir wants three Suno
#   Custom Mode fields (Style / Exclude / Lyrics) in a strict order, plus
#   slider settings. Pasting a whole Luma render into Fenrir's Style field
#   fails that test (in our earlier check, 1,646 characters scored 65/100,
#   over the 1,000-character Style limit, with a cliche warning).
#
#   So the bridge translates, it does not paste:
#     * Style is rebuilt in Fenrir's order, capped at 850 characters,
#       with at most 3 instruments named in Style. The rest of the
#       instrumentation stays in the per-section lyric cues, where it
#       belongs.
#     * Each Luma phase becomes one Fenrir LyricBlock. Phase name is the
#       header, description + techniques are the direction, and the
#       phase instrumentation is the instrumental cue.
#     * Mode is resolved, not assumed. Luma can say "Strictly
#       instrumental" while still adding a spoken intro on phase one.
#       If a spoken intro is present, the track is treated as
#       spoken-word, not instrumental -- otherwise Fenrir (correctly)
#       flags the unbracketed spoken text as sung vocals. If you
#       explicitly request instrumental mode, the spoken intro is
#       omitted and that omission is reported in the bridge notes.
#     * An Outro block with terminal language is appended, so Fenrir's
#       ending rule is satisfied and the assembled Lyrics end with
#       [End] (Fenrir appends that itself).
#     * A carrier is added to Production for spoken-word tracks, per
#       Fenrir's Carrier Law, if none is present already.
#     * Exclude items that also appear in Style are dropped and
#       reported, instead of leaving a contradictory instruction.
#
#   This bridge covers Luma's default mode: instrumental / spoken-word
#   compositions. It does NOT map a user's own sung lyrics onto Luma
#   phases. If you have sung lyrics, build them with Fenrir directly
#   (SunoPromptEngine.add_block) or use the `check` command below.
#
#   Nothing here connects to Suno or generates audio. The output is
#   paste-ready text for Suno Custom Mode v6, plus Fenrir's
#   rule-compliance score -- which is NOT a musical-quality prediction.

import argparse
import re as _bridge_re


def _clean_sentence(text):
    """Collapse whitespace and strip a trailing period for joining."""
    if not text:
        return ""
    text = " ".join(str(text).split())
    return text.rstrip(". ").strip()


def _strip_cliches(text):
    """Remove Fenrir's cliche words (whole words only) from a Style part."""
    if not text:
        return ""
    for word in CLICHES:
        text = _bridge_re.sub(rf"(?i)(?<![\w-]){word}(?![\w-])", "", text)
    return " ".join(text.split())


def _drop_negative_sentences(text):
    """Drop sentences containing Fenrir's negative words from a Style part.

    Negatives belong in Exclude Styles, never in Style, where naming the
    unwanted thing can summon it.
    """
    if not text:
        return ""
    sentences = [_clean_sentence(s) for s in str(text).split(".") if s.strip()]
    kept = [s for s in sentences if not NEGATIVE_WORDS.search(s)]
    return ". ".join(kept)


def _clean_style_part(text):
    return _strip_cliches(_drop_negative_sentences(_clean_sentence(text)))


def _resolve_genre(name):
    key = (name or "alternative").lower().strip().replace("-", "_").replace(" ", "_")
    for genre in Genre:
        if genre.value == key or key in genre.value or genre.value in key:
            return genre
    return Genre.ALTERNATIVE


def _resolve_moods(csv):
    moods = []
    for part in (csv or "intense").replace(",", " ").split():
        for mood in Mood:
            if mood.value.lower() == part.lower() or part.lower() in mood.value.lower():
                moods.append(mood)
                break
    return moods or [Mood.INTENSE]


def _resolve_texture(name):
    if not name:
        return None
    key = name.lower().strip().replace("-", "_").replace(" ", "_")
    for texture in ProductionTexture:
        if texture.value == key or key in texture.value:
            return texture
    return None


def _collect_instruments(composition):
    """Return [(instrument, first description, count)] in first-seen order."""
    order = []
    seen = {}
    for phase in composition.phases:
        instruments = getattr(phase.instrumentation, "instruments", {}) or {}
        for instrument, description in instruments.items():
            key = instrument.lower()
            if key not in seen:
                seen[key] = [instrument, _clean_sentence(description), 0]
                order.append(key)
            seen[key][2] += 1
    return [(seen[k][0], seen[k][1], seen[k][2]) for k in order]


def _style_instruments(instruments):
    """Pick at most 3 instruments for Style: most frequent first, ties keep first-seen order."""
    return sorted(instruments, key=lambda item: -item[2])[:3]


def _trim_style_parts(parts, limit=850):
    """Shorten the longest Style part until the built Style fits `limit`.

    Order is preserved: genre, tempo, vocals, instrumentation,
    arrangement, production, ending. Production and arrangement are
    trimmed first in practice because they are usually the longest.
    """
    fields = ["genre", "tempo", "vocals", "instrumentation", "arrangement", "production", "ending"]
    parts = {k: parts.get(k, "") for k in fields}

    def built():
        chosen = [parts[k] for k in fields if parts[k]]
        return ". ".join(p.rstrip(".") for p in chosen) + "." if chosen else ""

    while len(built()) > limit:
        candidates = [k for k in fields if len(parts[k]) > 30]
        if not candidates:
            break
        longest = max(candidates, key=lambda k: len(parts[k]))
        text = parts[longest]
        cut = int(len(text) * 0.8)
        shortened = text[:cut].rsplit(" ", 1)[0] if " " in text[:cut] else text[:cut]
        if shortened == text:
            break
        parts[longest] = shortened
    return parts


def luma_to_fenrir(composition, title=None, exclude_items=None,
                   model="v6", variety=0, style_influence=75, weirdness=25,
                   max_mode=True, instrumental_override=None):
    """Translate a Luma Composition into a Fenrir SunoPromptEngine.

    Returns (engine, notes) where notes is a list of human-readable
    translation decisions the user should know about.
    """
    notes = []
    title = title or composition.title or "Untitled Combined"

    # ── Mode resolution ──────────────────────────────────────────
    spoken_phases = [p for p in composition.phases if getattr(p, "spoken_word", None)]
    has_spoken = bool(spoken_phases)
    vocal_style_lower = (composition.vocal_style or "").lower()
    if instrumental_override:
        instrumental = True
        spoken = False
        if has_spoken:
            notes.append("Instrumental mode requested: Luma's spoken intro was omitted, "
                         "because an instrumental track must have no unbracketed text.")
    else:
        spoken = has_spoken
        instrumental = (not has_spoken) and ("instrumental" in vocal_style_lower)
    if spoken:
        notes.append("Mode resolved as spoken-word (not instrumental): Luma added a "
                     "spoken intro, so the track is validated as spoken-word.")
    elif instrumental:
        if instrumental_override:
            notes.append("Mode forced to instrumental by request.")
        else:
            notes.append("Mode resolved as instrumental: no spoken intro present and "
                         "Luma's vocal style is instrumental.")

    # ── Style, in Fenrir's order ─────────────────────────────────
    genre_text = composition.genres[0] if composition.genres else "Alternative Rock"
    tempo_text = composition.tempo.render() if composition.tempo else ""
    if spoken and spoken_phases:
        first_spoken = spoken_phases[0].spoken_word
        vocals_text = ", ".join(filter(None, [
            "spoken word", first_spoken.voice, first_spoken.delivery]))
    elif instrumental:
        vocals_text = "instrumental"
    else:
        vocals_text = _clean_style_part(composition.vocal_style) or "instrumental"

    instruments = _collect_instruments(composition)
    # Style names at most 3 instruments; the rest stay in section cues.
    style_instruments = _style_instruments(instruments)
    instrumentation_text = ". ".join(
        f"{name}: {description}" for name, description, _count in style_instruments
    )
    if len(instruments) > 3:
        notes.append(f"Style names 3 of {len(instruments)} instruments; the rest "
                     "are kept in the per-section instrumental cues.")

    section_names = []
    for phase in composition.phases:
        label = phase.section_type or phase.name
        if label and label not in section_names:
            section_names.append(label)
    # Section names belong in the Lyrics field, not Style (they read as
    # stray labels there). Style gets the energy arc in plain words.
    arrangement_text = _energy_arc_text(composition.phases)

    production_text = _clean_style_part(composition.production)
    needs_carrier = spoken
    if not needs_carrier:
        for phase in composition.phases:
            blob = " ".join([phase.description or ""] + list(phase.techniques or [])).lower()
            if any(term in blob for term in SILENCE_TERMS):
                needs_carrier = True
                break
    style_blob_for_carrier = " ".join([production_text, instrumentation_text]).lower()
    if needs_carrier and not _count_terms(style_blob_for_carrier, CARRIER_TERMS):
        production_text = (production_text + ". faint sub-bass hum carries underneath").strip(". ")
        notes.append("Carrier added to Production (faint sub-bass hum), per "
                     "Fenrir's Carrier Law for spoken-word / silence tracks.")

    last_phase = composition.phases[-1] if composition.phases else None
    if last_phase is not None and last_phase.energy in (EnergyLevel.WHISPER, EnergyLevel.SUBDUED):
        ending_text = "soft tape click, full-stop ending"
    else:
        ending_text = "abrupt full-stop ending"

    parts = _trim_style_parts({
        "genre": _clean_style_part(genre_text),
        "tempo": _clean_style_part(tempo_text),
        "vocals": _clean_style_part(vocals_text),
        "instrumentation": _clean_style_part(instrumentation_text),
        "arrangement": _clean_style_part(arrangement_text),
        "production": _clean_style_part(production_text),
        "ending": _clean_style_part(ending_text),
    }, limit=850)
    if len(". ".join(p for p in parts.values() if p)) > 850:
        notes.append("Style was trimmed toward 850 characters; check the "
                     "instrumentation and production sentences if a detail looks cut.")

    # ── Assemble the Fenrir engine ───────────────────────────────
    engine = SunoPromptEngine(title)
    engine.set_style(
        genre=parts["genre"], tempo=parts["tempo"], vocals=parts["vocals"],
        instrumentation=parts["instrumentation"], arrangement=parts["arrangement"],
        production=parts["production"], ending=parts["ending"],
    )
    if instrumental:
        engine.set_instrumental(True)
    if spoken:
        engine.set_spoken_word(True)
    engine.set_model(model)
    engine.set_variety(variety)
    engine.settings.style_influence = style_influence
    engine.settings.weirdness = weirdness
    engine.settings.max_mode = max_mode

    style_text = engine.style.build() if engine.style else ""
    for item in (exclude_items or []):
        item = item.strip()
        if not item:
            continue
        if _has_word(style_text, item):
            notes.append(f"Exclude item dropped because it also appears in Style: '{item}'.")
            continue
        engine.add_exclude(item)

    # ── Lyric blocks, one per Luma phase ─────────────────────────
    for phase in composition.phases:
        direction_parts = []
        if phase.description:
            direction_parts.append(_clean_sentence(phase.description))
        if phase.techniques:
            direction_parts.append(". ".join(_clean_sentence(t) for t in phase.techniques))
        direction = ". ".join(p for p in direction_parts if p)
        instrumental_cue = ""
        if getattr(phase.instrumentation, "instruments", None):
            instrumental_cue = phase.instrumentation.render()
        if phase.spoken_word and not instrumental:
            spoken_word = phase.spoken_word
            vocal_cue = ", ".join(filter(None, [
                "spoken word", spoken_word.voice, spoken_word.delivery, spoken_word.tone]))
            engine.add_block(
                header="Spoken Word",
                lyrics=[spoken_word.text],
                direction=direction or None,
                vocal=vocal_cue,
                instrumental=instrumental_cue or None,
            )
            # The phase's own section still gets a block below, without
            # repeating the spoken text.
            engine.add_block(
                header=phase.name or phase.section_type or "Section",
                direction=direction or None,
                instrumental=instrumental_cue or None,
            )
        else:
            engine.add_block(
                header=phase.name or phase.section_type or "Section",
                direction=direction or None,
                instrumental=instrumental_cue or None,
            )

    # ── Outro with terminal language ────────────────────────────
    outro_instrumental = ""
    if last_phase is not None and getattr(last_phase.instrumentation, "instruments", None):
        outro_instrumental = last_phase.instrumentation.render()
    engine.add_block(
        header="Outro",
        direction="full stop, the track ends",
        instrumental=outro_instrumental or None,
    )
    notes.append("Outro block appended with terminal language ('full stop, the "
                 "track ends'); Fenrir appends [End] after it.")
    return engine, notes


def compose_and_validate(genre="alternative", moods="intense", theme="", title="",
                         tempo_start=0, tempo_end=0, texture=None, archetype_key="",
                         spoken_intro=True, exclude_items=None, model="v6",
                         variety=0, style_influence=75, weirdness=25, max_mode=True,
                         instrumental_override=None):
    """Compose with Luma, translate with the bridge, validate with Fenrir.

    Returns a dict with the composition, the Fenrir engine, the
    paste-ready fields, the integrity score, the issues, and the
    bridge notes.
    """
    composition = PhaseComposer.compose(
        genre=_resolve_genre(genre),
        moods=_resolve_moods(moods),
        theme=theme,
        title=title,
        tempo_start=tempo_start,
        tempo_end=tempo_end,
        texture=_resolve_texture(texture),
        has_lyrics=False,
        archetype_key=archetype_key,
        spoken_intro=spoken_intro,
    )
    engine, notes = luma_to_fenrir(
        composition, title=title or composition.title,
        exclude_items=exclude_items, model=model, variety=variety,
        style_influence=style_influence, weirdness=weirdness, max_mode=max_mode,
        instrumental_override=instrumental_override,
    )
    issues = engine.validate()
    return {
        "composition": composition,
        "engine": engine,
        "paste_ready": engine.generate_paste_ready(),
        "issues": issues,
        "score": prompt_integrity_score(issues),
        "notes": notes,
    }


def _print_result(result, export_dir=None):
    engine = result["engine"]
    print(engine.generate_text())
    print()
    print("── BRIDGE NOTES " + "─" * 58)
    for note in result["notes"]:
        print(f"- {note}")
    print(f"- Prompt integrity score: {result['score']}/100 (rule compliance only, "
          "not a musical-quality prediction)")
    if export_dir is not None:
        path = engine.export_file(export_dir)
        print(f"Exported -> {path}")


def combined_main(argv=None):
    parser = argparse.ArgumentParser(
        description="Luma + Fenrir, combined in one file: compose with Luma, "
                    "translate to Fenrir's Suno v6 fields, and validate.")
    sub = parser.add_subparsers(dest="command")

    p_compose = sub.add_parser("compose", help="Compose with Luma, translate, validate.")
    p_compose.add_argument("--genre", default="alternative")
    p_compose.add_argument("--mood", default="intense",
                           help="Comma-separated moods, e.g. intense,dark")
    p_compose.add_argument("--theme", default="")
    p_compose.add_argument("--title", default="")
    p_compose.add_argument("--tempo", type=int, default=0)
    p_compose.add_argument("--tempo-end", type=int, default=0)
    p_compose.add_argument("--texture", default="")
    p_compose.add_argument("--archetype", default="")
    p_compose.add_argument("--no-spoken", action="store_true",
                           help="Disable Luma's spoken intro.")
    p_compose.add_argument("--instrumental", action="store_true",
                           help="Force instrumental mode (spoken intro is omitted).")
    p_compose.add_argument("--exclude", default="",
                           help="Comma-separated Exclude Styles items.")
    p_compose.add_argument("--model", default="v6", choices=["v6", "v6-wild", "v6-mini"])
    p_compose.add_argument("--variety", type=int, default=0)
    p_compose.add_argument("--style-influence", type=int, default=75)
    p_compose.add_argument("--weirdness", type=int, default=25)
    p_compose.add_argument("--no-max-mode", action="store_true")
    p_compose.add_argument("--export-dir", default="./suno_prompts")
    p_compose.add_argument("--no-export", action="store_true")
    p_compose.add_argument("--cue-style", default="paren", choices=["paren", "bracket"],
                           help="Write section cues as (parentheses) or [brackets].")

    p_check = sub.add_parser("check", help="Validate an existing prompt with Fenrir only.")
    p_check.add_argument("--style", default="")
    p_check.add_argument("--exclude", default="")
    p_check.add_argument("--lyrics", default="")
    p_check.add_argument("--lyrics-file", default="")
    p_check.add_argument("--instrumental", action="store_true")
    p_check.add_argument("--spoken-word", action="store_true")

    sub.add_parser("demo", help="Run a sample Luma -> Fenrir composition and validation.")

    args = parser.parse_args(argv)
    if args.command == "compose":
        exclude_items = [i.strip() for i in args.exclude.split(",") if i.strip()]
        result = compose_and_validate(
            genre=args.genre, moods=args.mood, theme=args.theme, title=args.title,
            tempo_start=args.tempo, tempo_end=args.tempo_end, texture=args.texture,
            archetype_key=args.archetype, spoken_intro=not args.no_spoken,
            exclude_items=exclude_items, model=args.model, variety=args.variety,
            style_influence=args.style_influence, weirdness=args.weirdness,
            max_mode=not args.no_max_mode,
            instrumental_override=args.instrumental or None,
        )
        if args.cue_style == "bracket":
            result["engine"].cue_style = "bracket"
            result["score"] = prompt_integrity_score(result["engine"].validate())
            result["notes"].append("Cue style: [brackets] (listening test against the "
                                   "default (parentheses) format).")
        _print_result(result, export_dir=None if args.no_export else args.export_dir)
    elif args.command == "check":
        lyrics = args.lyrics
        if args.lyrics_file:
            lyrics = Path(args.lyrics_file).read_text(encoding="utf-8")
        settings = SunoSettings()
        issues = review(args.style, args.exclude, lyrics, settings,
                        instrumental=args.instrumental, spoken_word=args.spoken_word)
        print(f"Prompt integrity score: {prompt_integrity_score(issues)}/100 "
              "(rule compliance only)\n")
        print(coach_report(issues))
    elif args.command == "demo":
        result = compose_and_validate(
            genre="alternative", moods="intense", theme="a signal in the static",
            title="Combined Demo", tempo_start=90,
            exclude_items=["autotune", "cheerful"],
        )
        _print_result(result, export_dir=None)
    else:
        parser.print_help()
    return 0

# ======================================================================
# SECTION 2: infinity density + micro-direction
# ======================================================================

#!/usr/bin/env python3
"""
infinity_fenrir_suno_v6 -- syllable-to-BPM density + micro-direction validator
================================================================================

A companion to Cyberwolf Fenrir v3.1, not a replacement for it. Fenrir
checks Style length, front-loading, cliches, negatives, [End]/outro
rules, instrumental/spoken-word rules, and so on. It does NOT check
whether a lyric line is physically singable at the song's tempo, or
whether a parenthetical direction is so long it eats the line it is
supposed to direct. This module checks exactly those two things.

WHAT IT CHECKS
1. Syllable-to-BPM density, per lyric line.
   Every sung line is allocated a number of beats (default: 4 beats,
   one bar in 4/4). At a given BPM, that allocation is a fixed number
   of seconds:

       seconds_per_line  = beats_per_line * 60 / BPM
       syllables_per_sec = syllables / seconds_per_line
       seconds_per_syll  = seconds_per_line / syllables
       syllables_per_beat = syllables / beats_per_line

   A line can have a reasonable syllables-per-beat count and still
   rush, because the same 4 beats last 3.5 seconds at 68 BPM but only
   1.7 seconds at 140 BPM. Syllables-per-second is therefore the
   primary metric; syllables-per-beat is a secondary check for
   awkward subdivision (more than 6 syllables on one beat).

   Thresholds are delivery-dependent, because a whisper, a sung line,
   and a rap verse do not have the same ceiling:

       delivery   warn above    fail above
       --------   ----------    ----------
       sung       4.0 syl/sec   5.5 syl/sec
       spoken     4.5 syl/sec   6.0 syl/sec
       whisper    3.5 syl/sec   5.0 syl/sec  (whispers need breath)
       rap        6.0 syl/sec   7.5 syl/sec

   A failed line gets a concrete fix in its issue text: how many
   syllables it can carry at the warn threshold, how many beats it
   would need, or how slow the BPM would need to be for that delivery.

   Consecutive fast lines are also flagged: three WARN/ERROR lines in
   a row with no rest cue in between is a breath problem, not just a
   speed problem.

2. Parenthetical micro-direction length, per line.
   Two very different things are both written in parentheses, so they
   get two different limits:

   * Section cues -- a whole parenthetical line after a [Header], e.g.
     ``(instrumental: bowed cello ...)``. These carry the section's
     direction, so they are allowed to be long, but not endless.
     Soft limit 240 characters / 36 words, hard limit 320 / 48 words.
   * Inline micro-directions -- a parenthetical inside a sung line,
     e.g. ``Hush little baby (whispered) don't say a word``. These sit
     inside the line's own timing, so they must be short.
     Soft limit 40 characters / 7 words, hard limit 80 / 12 words.

   The section-cue limits are calibrated, not invented: Jay's
   Halloween competition prompt (Fenrir 88/100, lyrics unchanged) has
   section cues up to 220 characters / 30 words, and all of them pass
   these limits. A cue over 320 characters is longer than anything in
   that prompt and is flagged as likely to be ignored, truncated, or
   sung. Section totals are also checked: more than 400 characters of
   cues in one section warns, more than 600 fails, and more than 4
   cues in one section is a tip to consolidate.

   Parentheticals that contain only note names, e.g. ``(F#)`` or
   ``(C)``, are exempt from the inline length check -- they are
   markers, not directions.

WHAT IT DOES NOT DO
* It does not connect to Suno, generate audio, or guarantee a render.
  Suno does not publish a syllable timing model, and it does not
  guarantee that a line gets exactly 4 beats. The beats-per-line
  assumption is yours to change (see ``beats_per_line`` and
  ``section_beats``). If Suno gives a line 8 beats instead of 4, a
  flagged line may be fine -- and vice versa. Listen to both takes.
* Syllable counting is an estimate (vowel-group counting with a few
  common exceptions). It is usually within one syllable per line for
  ordinary English, and it is wrong more often on names, invented
  words, and heavy hyphenation. Treat a line sitting exactly on a
  threshold as a judgement call, not a verdict.
* The score below is rule compliance for these two checks only. It is
  NOT a Fenrir integrity score and NOT a musical-quality prediction.
  Issue levels use Fenrir's vocabulary (ERROR / WARN / TIP) and the
  same field order (level, area, message, why, fix), so issues from
  this module can be appended to a Fenrir issue list if you import
  both modules -- this module itself imports nothing but the standard
  library and does not import Fenrir.

QUICK START
    from infinity_fenrir_suno_v6 import validate

    report = validate(lyrics, bpm=68)                       # BPM directly
    report = validate(lyrics, style="... 68 BPM, ...")      # or parsed from Style
    print(report.text())
    print(report.to_json())

    # CLI:
    python infinity_fenrir_suno_v6.py --demo
    python infinity_fenrir_suno_v6.py --lyrics-file song.txt --bpm 68
    python infinity_fenrir_suno_v6.py --lyrics-file song.txt --style-file style.txt --delivery whisper --format json
"""


import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Union

__version__ = "1.0.0"
__all__ = [
    "count_syllables",
    "count_syllables_in_word",
    "parse_bpm",
    "parse_bpm_range",
    "parse_sections",
    "line_density",
    "validate",
    "validate_density",
    "validate_micro_directions",
    "density_score",
    "report_text",
    "DensityIssue",
    "Report",
    "LineResult",
    "CueResult",
    "SectionResult",
    "DensityLimits",
    "MicroDirectionLimits",
]

# ──────────────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────────────

_BPM_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:bpm|beats per minute)", re.I)
_WORD_RE = re.compile(r"[a-zA-Z']+")
_VOWEL_GROUP_RE = re.compile(r"[aeiouy]+")
_PAREN_RE = re.compile(r"\(([^()]*)\)")
_NOTE_ONLY_RE = re.compile(
    r"^\s*(?:[A-G](?:#|b)?(?:m|maj|min|7|sus|dim)?)(?:\s*,\s*(?:[A-G](?:#|b)?(?:m|maj|min|7|sus|dim)?))*\s*$"
)

# Syllables-per-second thresholds by delivery: (warn_above, fail_above).
DELIVERY_LIMITS: Dict[str, tuple] = {
    "sung": (4.0, 5.5),
    "spoken": (4.5, 6.0),
    "whisper": (3.5, 5.0),
    "rap": (6.0, 7.5),
}

# Words whose vowel-group count is reliably wrong, and the right answer.
# Kept small on purpose: every entry here is a word the naive counter
# gets wrong in a predictable direction. Callers can pass their own
# exceptions to count_syllables() instead of editing this list.
SYLLABLE_EXCEPTIONS: Dict[str, int] = {
    "every": 2,
    "everyone": 3,
    "business": 2,
    "different": 3,
    "family": 3,
    "interesting": 4,
    "chocolate": 3,
    "vegetable": 3,
    "comfortable": 4,
    "probably": 3,
    "especially": 4,
    "separate": 3,
    "desperate": 3,
    "temperature": 4,
    "laboratory": 5,
    "onomatopoeia": 6,
}

_DIGIT_SYLLABLES: Dict[str, int] = {
    "0": 1, "1": 1, "2": 1, "3": 1, "4": 1,
    "5": 1, "6": 1, "7": 2, "8": 1, "9": 1,
}

DENSITY_LEVEL_COST = {"ERROR": 25, "WARN": 8, "TIP": 2, "FIXED": 0}


# ──────────────────────────────────────────────────────────────────────
# Data classes (Issue mirrors Fenrir's field order, so the two lists mix)
# ──────────────────────────────────────────────────────────────────────

@dataclass
class DensityIssue:
    level: str  # ERROR | WARN | TIP
    area: str   # Density | Micro-direction
    message: str
    why: str
    fix: str
    section: str = ""
    line_no: int = 0

    def render(self) -> str:
        icon = {"ERROR": "✖", "WARN": "⚠", "TIP": "➜"}.get(self.level, "·")
        where = f" [{self.section} · line {self.line_no}]" if self.section else ""
        return (f"{icon} [{self.level} · {self.area}]{where} {self.message}\n"
                f"    Why: {self.why}\n"
                f"    Fix: {self.fix}")

    def to_dict(self) -> Dict:
        return {
            "level": self.level, "area": self.area, "message": self.message,
            "why": self.why, "fix": self.fix,
            "section": self.section, "line_no": self.line_no,
        }


@dataclass
class DensityLimits:
    delivery: str = "sung"
    warn_sps: float = 4.0
    fail_sps: float = 5.5
    warn_spb: float = 4.0   # tip above this many syllables per beat
    fail_spb: float = 6.0   # warn above this many syllables per beat
    consecutive_fast_limit: int = 3  # fast lines in a row before a breath flag

    @classmethod
    def from_delivery(cls, delivery: str) -> "DensityLimits":
        key = delivery.lower().strip()
        if key not in DELIVERY_LIMITS:
            raise ValueError(
                f"Unknown delivery {delivery!r}. Choose one of: "
                f"{', '.join(sorted(DELIVERY_LIMITS))}."
            )
        warn_sps, fail_sps = DELIVERY_LIMITS[key]
        return cls(delivery=key, warn_sps=warn_sps, fail_sps=fail_sps)


@dataclass
class MicroDirectionLimits:
    cue_soft_chars: int = 240
    cue_hard_chars: int = 320
    cue_soft_words: int = 36
    cue_hard_words: int = 48
    inline_soft_chars: int = 40
    inline_hard_chars: int = 80
    inline_soft_words: int = 7
    inline_hard_words: int = 12
    section_total_warn_chars: int = 400
    section_total_fail_chars: int = 600
    section_cue_count_tip: int = 4


@dataclass
class CueResult:
    section: str
    line_no: int
    kind: str  # vocal | instrumental | foley | direction | inline | note
    text: str  # inner text, without the parentheses
    chars: int
    words: int
    level: str = "OK"
    reasons: List[str] = field(default_factory=list)
    inline: bool = False

    def to_dict(self) -> Dict:
        return {
            "section": self.section, "line_no": self.line_no, "kind": self.kind,
            "text": self.text, "chars": self.chars, "words": self.words,
            "level": self.level, "reasons": self.reasons, "inline": self.inline,
        }


@dataclass
class LineResult:
    section: str
    line_no: int
    text: str
    syllables: int
    beats: float
    seconds: float
    syllables_per_second: float
    seconds_per_syllable: float
    syllables_per_beat: float
    level: str = "OK"
    reasons: List[str] = field(default_factory=list)
    max_syllables_at_warn: int = 0
    beats_needed_at_warn: float = 0.0
    bpm_needed_at_warn: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "section": self.section, "line_no": self.line_no, "text": self.text,
            "syllables": self.syllables, "beats": self.beats,
            "seconds": round(self.seconds, 2),
            "syllables_per_second": round(self.syllables_per_second, 2),
            "seconds_per_syllable": round(self.seconds_per_syllable, 3),
            "syllables_per_beat": round(self.syllables_per_beat, 2),
            "level": self.level, "reasons": self.reasons,
            "max_syllables_at_warn": self.max_syllables_at_warn,
            "beats_needed_at_warn": round(self.beats_needed_at_warn, 1),
            "bpm_needed_at_warn": round(self.bpm_needed_at_warn, 1),
        }


@dataclass
class SectionResult:
    header: str
    lines: List[LineResult] = field(default_factory=list)
    cues: List[CueResult] = field(default_factory=list)
    total_cue_chars: int = 0

    @property
    def mean_sps(self) -> float:
        if not self.lines:
            return 0.0
        return sum(line.syllables_per_second for line in self.lines) / len(self.lines)

    @property
    def max_sps(self) -> float:
        return max((line.syllables_per_second for line in self.lines), default=0.0)

    def to_dict(self) -> Dict:
        return {
            "header": self.header,
            "mean_syllables_per_second": round(self.mean_sps, 2),
            "max_syllables_per_second": round(self.max_sps, 2),
            "total_cue_chars": self.total_cue_chars,
            "lines": [line.to_dict() for line in self.lines],
            "cues": [cue.to_dict() for cue in self.cues],
        }


@dataclass
class Report:
    bpm: float
    delivery: str
    beats_per_line: float
    sections: List[SectionResult]
    issues: List[DensityIssue]
    score: int

    @property
    def counts(self) -> Dict[str, int]:
        counts = {"ERROR": 0, "WARN": 0, "TIP": 0}
        for issue in self.issues:
            if issue.level in counts:
                counts[issue.level] += 1
        return counts

    @property
    def all_lines(self) -> List[LineResult]:
        return [line for section in self.sections for line in section.lines]

    @property
    def worst_line(self) -> Optional[LineResult]:
        lines = self.all_lines
        return max(lines, key=lambda line: line.syllables_per_second) if lines else None

    def text(self) -> str:
        return report_text(self)

    def to_dict(self) -> Dict:
        return {
            "bpm": self.bpm, "delivery": self.delivery,
            "beats_per_line": self.beats_per_line, "score": self.score,
            "counts": self.counts,
            "sections": [section.to_dict() for section in self.sections],
            "issues": [issue.to_dict() for issue in self.issues],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


# ──────────────────────────────────────────────────────────────────────
# Syllable counting
# ──────────────────────────────────────────────────────────────────────

def count_syllables_in_word(word: str, exceptions: Optional[Dict[str, int]] = None) -> int:
    """Estimate syllables in one word (vowel groups, with fixes).

    Rules, in order:
    * digits use _DIGIT_SYLLABLES (7 = "seven" = 2, the rest = 1);
    * hyphenated words are split and summed;
    * a word in `exceptions` (default SYLLABLE_EXCEPTIONS) wins outright;
    * otherwise count vowel groups, then subtract one for a silent
      final 'e' -- except after -le / -ee, and except -ted / -ded
      ("wanted", "needed" keep their second syllable).
    Every word counts as at least 1 syllable.
    """
    if not word:
        return 0
    clean = word.strip().lower().strip("'")
    if not clean:
        return 0
    if clean.isdigit():
        return sum(_DIGIT_SYLLABLES.get(digit, 1) for digit in clean)
    if "-" in clean:
        return sum(count_syllables_in_word(part, exceptions) for part in clean.split("-") if part)
    table = SYLLABLE_EXCEPTIONS if exceptions is None else exceptions
    if clean in table:
        return table[clean]
    letters = clean.strip("'")
    groups = _VOWEL_GROUP_RE.findall(letters)
    n = len(groups)
    if letters.endswith("e") and n > 1:
        if not letters.endswith(("le", "ee")) and not letters.endswith(("ted", "ded")):
            n -= 1
    n = _silent_suffix_adjust(letters, n)
    return max(1, n)


def count_syllables(text: str, exceptions: Optional[Dict[str, int]] = None,
                    strip_parentheticals: bool = True) -> int:
    """Estimate syllables in a line of lyrics.

    Parentheticals are stripped by default: a (vocal: ...) or
    (instrumental: ...) direction is not sung, so its words must not
    count toward the line's density. Set strip_parentheticals=False
    only if you deliberately want directions counted.
    """
    if not text:
        return 0
    if strip_parentheticals:
        text = _PAREN_RE.sub(" ", text)
    total = 0
    for token in _WORD_RE.findall(text.lower()):
        token = token.strip("'")
        if not token:
            continue
        # A token that is only an apostrophe fragment (e.g. the 's in
        # "it's" is already part of that word via _WORD_RE) is skipped
        # by the regex itself; anything left here is a real word.
        total += count_syllables_in_word(token, exceptions)
    return total


# ──────────────────────────────────────────────────────────────────────
# BPM parsing
# ──────────────────────────────────────────────────────────────────────

def parse_bpm_range(style: str) -> Optional[tuple]:
    """Return (min_bpm, max_bpm) found in a Style string, or None."""
    if not style:
        return None
    values = [float(m.group(1)) for m in _BPM_RE.finditer(style)]
    if not values:
        return None
    return (min(values), max(values))


def parse_bpm(style: str) -> Optional[float]:
    """Return the fastest BPM found in a Style string, or None.

    The fastest BPM is the density worst case: a line that is fine at
    the opening tempo can rush once the tempo builds. For a single
    tempo ("68 BPM") this is just that tempo.
    """
    found = parse_bpm_range(style)
    return found[1] if found else None


# ──────────────────────────────────────────────────────────────────────
# Lyrics parsing (standalone; same header/cue conventions as Fenrir)
# ──────────────────────────────────────────────────────────────────────

def _is_cue_line(line: str) -> bool:
    s = line.strip()
    return s.startswith("(") and s.endswith(")")


def _cue_kind(inner: str) -> str:
    if ":" in inner:
        label = inner.split(":", 1)[0].strip().lower()
        if label in ("vocal", "instrumental", "foley"):
            return label
    if inner.strip().lower() in ("no vocals",):
        return "direction"
    return "direction"


@dataclass
class _ParsedSection:
    header: str
    cues: List[CueResult]
    lyric_lines: List[tuple]  # (line_no, raw_text)


def parse_sections(lyrics: str) -> List[_ParsedSection]:
    """Split lyrics into sections, keeping source line numbers.

    A [Header] line starts a section. A line that is entirely one
    parenthetical becomes a section cue. Anything else is a lyric
    line, with its inline parentheticals extracted separately during
    validation. Lines before the first header go under "(no header)".
    "[End]" is a terminator, not a section.
    """
    sections: List[_ParsedSection] = []
    current: Optional[_ParsedSection] = None
    for line_no, raw in enumerate(lyrics.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            header = line[1:-1].strip()
            if header.lower() == "end":
                current = None
                continue
            if current is not None and _is_command_tag(header):
                continue  # [Vocal: ...], [Instrumental: ...] etc. direct this section
            current = _ParsedSection(header=header, cues=[], lyric_lines=[])
            sections.append(current)
            continue
        if current is None:
            current = _ParsedSection(header="(no header)", cues=[], lyric_lines=[])
            sections.append(current)
        if _is_cue_line(line):
            inner = line[1:-1].strip()
            current.cues.append(CueResult(
                section=current.header, line_no=line_no, kind=_cue_kind(inner),
                text=inner, chars=len(inner), words=len(inner.split()),
            ))
        else:
            current.lyric_lines.append((line_no, line))
    return sections


# ──────────────────────────────────────────────────────────────────────
# Density
# ──────────────────────────────────────────────────────────────────────

def line_density(syllables: int, bpm: float, beats_per_line: float) -> Dict[str, float]:
    """Density metrics for one line at one tempo.

    Returns seconds, syllables_per_second, seconds_per_syllable and
    syllables_per_beat. A line with 0 syllables is silent/rest: all
    rates are 0.
    """
    if bpm <= 0:
        raise ValueError(f"BPM must be positive, got {bpm}.")
    if beats_per_line <= 0:
        raise ValueError(f"beats_per_line must be positive, got {beats_per_line}.")
    seconds = beats_per_line * 60.0 / bpm
    if syllables <= 0:
        return {"seconds": seconds, "syllables_per_second": 0.0,
                "seconds_per_syllable": 0.0, "syllables_per_beat": 0.0}
    return {
        "seconds": seconds,
        "syllables_per_second": syllables / seconds,
        "seconds_per_syllable": seconds / syllables,
        "syllables_per_beat": syllables / beats_per_line,
    }


def _beats_for_section(header: str, default: float,
                       section_beats: Optional[Union[float, Dict[str, float], Callable[[str], float]]]) -> float:
    if section_beats is None:
        return default
    if callable(section_beats):
        return float(section_beats(header))
    if isinstance(section_beats, dict):
        header_lower = header.lower()
        for key, beats in section_beats.items():
            if key.lower() in header_lower:
                return float(beats)
        return default
    return float(section_beats)


def validate_density(lyrics: str, bpm: float, beats_per_line: float = 4.0,
                     delivery: str = "sung", limits: Optional[DensityLimits] = None,
                     section_beats: Optional[Union[float, Dict[str, float], Callable[[str], float]]] = None,
                     exceptions: Optional[Dict[str, int]] = None) -> List[DensityIssue]:
    """Density issues only (see validate() for the full report)."""
    limits = limits or DensityLimits.from_delivery(delivery)
    issues: List[DensityIssue] = []
    for section in parse_sections(lyrics):
        beats = _beats_for_section(section.header, beats_per_line, section_beats)
        consecutive_fast = 0
        for line_no, raw in section.lyric_lines:
            syllables = count_syllables(raw, exceptions)
            metrics = line_density(syllables, bpm, beats)
            sps = metrics["syllables_per_second"]
            spb = metrics["syllables_per_beat"]
            level = "OK"
            reasons = []
            if sps >= limits.fail_sps:
                level, reasons = "ERROR", [f"{sps:.2f} syllables/sec (fail above {limits.fail_sps})"]
            elif sps >= limits.warn_sps:
                level, reasons = "WARN", [f"{sps:.2f} syllables/sec (warn above {limits.warn_sps})"]
            if spb >= limits.fail_spb and level != "ERROR":
                level = "WARN"
                reasons.append(f"{spb:.1f} syllables per beat")
            elif spb >= limits.warn_spb and level == "OK":
                level, reasons = "TIP", [f"{spb:.1f} syllables per beat"]
            if level in ("ERROR", "WARN"):
                consecutive_fast += 1
            else:
                consecutive_fast = 0
            if level != "OK":
                max_at_warn = int(limits.warn_sps * metrics["seconds"])
                beats_needed = (syllables * bpm / (60.0 * limits.warn_sps)) if limits.warn_sps else beats
                bpm_needed = (limits.warn_sps * 60.0 * beats / syllables) if syllables else bpm
                fix = (
                    f"Cut it to {max_at_warn} syllables or fewer; or give this line "
                    f"{math.ceil(beats_needed)} beats instead of {beats:g}; or slow this "
                    f"section to about {bpm_needed:.0f} BPM for a {limits.delivery} delivery."
                )
                issues.append(DensityIssue(
                    level=level, area="Density",
                    message=(f"Line is too dense at {bpm:g} BPM: "
                             f"{syllables} syllables in {metrics['seconds']:.2f}s "
                             f"({sps:.2f} syllables/sec, {metrics['seconds_per_syllable']:.2f}s per syllable)."),
                    why=("At this speed the voice has too little time per syllable, "
                          "so Suno rushes the line, swallows consonants, or clips "
                          "the end to fit the bar."),
                    fix=fix, section=section.header, line_no=line_no,
                ))
            if consecutive_fast >= limits.consecutive_fast_limit:
                issues.append(DensityIssue(
                    level="WARN", area="Density",
                    message=(f"Section has {consecutive_fast} fast lines in a row "
                             "with no rest between them."),
                    why="Speed alone is survivable; speed with no breath is not. "
                         "Back-to-back fast lines leave nowhere to breathe, so the "
                         "later lines rush hardest.",
                    fix=("Insert a rest, a held note, or an instrumental beat between "
                          "fast lines, or slow one of the lines in the run."),
                    section=section.header, line_no=line_no,
                ))
                consecutive_fast = 0  # report each run once
    return issues


# ──────────────────────────────────────────────────────────────────────
# Micro-direction length
# ──────────────────────────────────────────────────────────────────────

def _check_length(chars: int, words: int, soft_chars: int, hard_chars: int,
                  soft_words: int, hard_words: int) -> tuple:
    """Return (level, reasons) for one parenthetical's length."""
    over_hard = chars > hard_chars or words > hard_words
    over_soft = chars > soft_chars or words > soft_words
    if over_hard:
        return "ERROR", [f"{chars} characters, {words} words (hard limit {hard_chars} chars / {hard_words} words)"]
    if over_soft:
        return "WARN", [f"{chars} characters, {words} words (soft limit {soft_chars} chars / {soft_words} words)"]
    return "OK", []


def validate_micro_directions(lyrics: str,
                              limits: Optional[MicroDirectionLimits] = None) -> List[DensityIssue]:
    """Micro-direction length issues only (see validate() for the full report)."""
    limits = limits or MicroDirectionLimits()
    issues: List[DensityIssue] = []
    for section in parse_sections(lyrics):
        total_cue_chars = 0
        for cue in section.cues:
            total_cue_chars += cue.chars
            level, reasons = _check_length(
                cue.chars, cue.words,
                limits.cue_soft_chars, limits.cue_hard_chars,
                limits.cue_soft_words, limits.cue_hard_words,
            )
            if level != "OK":
                issues.append(DensityIssue(
                    level=level, area="Micro-direction",
                    message=f"{cue.kind} cue is too long: {reasons[0]}.",
                    why=("A direction longer than the section it directs competes "
                          "with the music: Suno may ignore the tail, truncate it, "
                          "or -- worst -- sing part of it."),
                    fix=("Split it into two shorter cues, or move the detail that "
                          "matters most to the front and cut the rest. Aim for "
                          f"under {limits.cue_soft_chars} characters."),
                    section=section.header, line_no=cue.line_no,
                ))
        # Inline parentheticals inside sung lines.
        for line_no, raw in section.lyric_lines:
            for match in _PAREN_RE.finditer(raw):
                inner = match.group(1).strip()
                if not inner:
                    continue
                if _NOTE_ONLY_RE.match(inner):
                    continue  # (F#), (C) and friends are markers, not directions
                chars, words = len(inner), len(inner.split())
                level, reasons = _check_length(
                    chars, words,
                    limits.inline_soft_chars, limits.inline_hard_chars,
                    limits.inline_soft_words, limits.inline_hard_words,
                )
                if level != "OK":
                    issues.append(DensityIssue(
                        level=level, area="Micro-direction",
                        message=f"Inline direction inside a sung line is too long: {reasons[0]}.",
                        why=("An inline direction sits inside the line's own timing. "
                              "A long one steals time from the words around it and "
                              "is the most likely kind of parenthetical to get sung."),
                        fix=("Move the direction to a section cue above the line, "
                              f"or shorten it to under {limits.inline_soft_chars} characters, "
                              "e.g. (whispered) or (held note)."),
                        section=section.header, line_no=line_no,
                    ))
        if total_cue_chars > limits.section_total_fail_chars:
            issues.append(DensityIssue(
                level="ERROR", area="Micro-direction",
                message=f"Section carries {total_cue_chars} characters of section cues.",
                why="When the directions outweigh the section, Suno has to choose "
                     "what to honour, and it does not choose reliably.",
                fix=f"Cut the section's cues to under {limits.section_total_warn_chars} characters in total.",
                section=section.header, line_no=section.cues[0].line_no if section.cues else 0,
            ))
        elif total_cue_chars > limits.section_total_warn_chars:
            issues.append(DensityIssue(
                level="WARN", area="Micro-direction",
                message=f"Section carries {total_cue_chars} characters of section cues.",
                why="Several long cues in one section dilute each other; the last "
                     "one is the most likely to be dropped.",
                fix=f"Keep the one cue that changes the sound and trim the rest, "
                     f"aiming for under {limits.section_total_warn_chars} characters in total.",
                section=section.header, line_no=section.cues[0].line_no if section.cues else 0,
            ))
        if len(section.cues) > limits.section_cue_count_tip:
            issues.append(DensityIssue(
                level="TIP", area="Micro-direction",
                message=f"Section has {len(section.cues)} section cues.",
                why="Nothing is wrong yet, but every extra cue is another "
                     "instruction competing for the same few seconds.",
                fix="Consolidate cues that describe the same thing into one cue.",
                section=section.header, line_no=section.cues[0].line_no if section.cues else 0,
            ))
    return issues


# ──────────────────────────────────────────────────────────────────────
# Full validation + report
# ──────────────────────────────────────────────────────────────────────

def density_score(issues: List[DensityIssue]) -> int:
    """100 minus Fenrir-style costs: 25 per ERROR, 8 per WARN, 2 per TIP."""
    return max(0, 100 - sum(DENSITY_LEVEL_COST.get(issue.level, 0) for issue in issues))


def validate(lyrics: str, bpm: Optional[float] = None, style: Optional[str] = None,
             beats_per_line: float = 4.0, delivery: str = "sung",
             density_limits: Optional[DensityLimits] = None,
             micro_limits: Optional[MicroDirectionLimits] = None,
             section_beats: Optional[Union[float, Dict[str, float], Callable[[str], float]]] = None,
             exceptions: Optional[Dict[str, int]] = None) -> Report:
    """Validate density and micro-direction length for a whole lyric text.

    BPM is required for density: pass bpm= directly, or pass style=
    containing a tempo such as "68 BPM" (the fastest BPM in the Style
    is used, since that is the worst case). Raises ValueError if
    neither gives a BPM, if BPM/beats are not positive, or if the
    delivery is unknown.
    """
    if bpm is None and style is not None:
        bpm = parse_bpm(style)
    if bpm is None:
        raise ValueError(
            "BPM is required for density validation: pass bpm=68 (or any tempo), "
            "or pass style= containing a tempo such as '68 BPM'."
        )
    if bpm <= 0:
        raise ValueError(f"BPM must be positive, got {bpm}.")
    if beats_per_line <= 0:
        raise ValueError(f"beats_per_line must be positive, got {beats_per_line}.")
    limits = density_limits or DensityLimits.from_delivery(delivery)
    micro = micro_limits or MicroDirectionLimits()

    parsed = parse_sections(lyrics)
    sections: List[SectionResult] = []
    for section in parsed:
        beats = _beats_for_section(section.header, beats_per_line, section_beats)
        line_results: List[LineResult] = []
        for line_no, raw in section.lyric_lines:
            syllables = count_syllables(raw, exceptions)
            metrics = line_density(syllables, bpm, beats)
            sps = metrics["syllables_per_second"]
            spb = metrics["syllables_per_beat"]
            level = "OK"
            reasons = []
            if sps >= limits.fail_sps:
                level, reasons = "ERROR", [f"{sps:.2f} syl/sec >= fail {limits.fail_sps}"]
            elif sps >= limits.warn_sps:
                level, reasons = "WARN", [f"{sps:.2f} syl/sec >= warn {limits.warn_sps}"]
            elif spb >= limits.warn_spb:
                level, reasons = "TIP", [f"{spb:.1f} syl/beat >= tip {limits.warn_spb}"]
            if spb >= limits.fail_spb and level == "TIP":
                level, reasons = "WARN", [f"{spb:.1f} syl/beat >= {limits.fail_spb}"]
            max_at_warn = int(limits.warn_sps * metrics["seconds"])
            beats_needed = (syllables * bpm / (60.0 * limits.warn_sps)) if limits.warn_sps else beats
            bpm_needed = (limits.warn_sps * 60.0 * beats / syllables) if syllables else bpm
            line_results.append(LineResult(
                section=section.header, line_no=line_no, text=raw,
                syllables=syllables, beats=beats, seconds=metrics["seconds"],
                syllables_per_second=sps, seconds_per_syllable=metrics["seconds_per_syllable"],
                syllables_per_beat=spb, level=level, reasons=reasons,
                max_syllables_at_warn=max_at_warn, beats_needed_at_warn=beats_needed,
                bpm_needed_at_warn=bpm_needed,
            ))
        cue_results: List[CueResult] = []
        for cue in section.cues:
            level, reasons = _check_length(
                cue.chars, cue.words,
                micro.cue_soft_chars, micro.cue_hard_chars,
                micro.cue_soft_words, micro.cue_hard_words,
            )
            cue_results.append(CueResult(
                section=cue.section, line_no=cue.line_no, kind=cue.kind,
                text=cue.text, chars=cue.chars, words=cue.words,
                level=level, reasons=reasons,
            ))
        for line_no, raw in section.lyric_lines:
            for match in _PAREN_RE.finditer(raw):
                inner = match.group(1).strip()
                if not inner or _NOTE_ONLY_RE.match(inner):
                    continue
                chars, words = len(inner), len(inner.split())
                level, reasons = _check_length(
                    chars, words,
                    micro.inline_soft_chars, micro.inline_hard_chars,
                    micro.inline_soft_words, micro.inline_hard_words,
                )
                cue_results.append(CueResult(
                    section=section.header, line_no=line_no, kind="inline",
                    text=inner, chars=chars, words=words,
                    level=level, reasons=reasons, inline=True,
                ))
        sections.append(SectionResult(
            header=section.header, lines=line_results, cues=cue_results,
            total_cue_chars=sum(cue.chars for cue in section.cues),
        ))

    issues = validate_density(lyrics, bpm, beats_per_line, delivery, limits, section_beats, exceptions)
    issues += validate_micro_directions(lyrics, micro)
    # Order issues the way a reader scans a song: by section, then by line.
    section_order = {section.header: i for i, section in enumerate(parsed)}
    issues.sort(key=lambda issue: (section_order.get(issue.section, 999), issue.line_no))
    return Report(
        bpm=float(bpm), delivery=limits.delivery, beats_per_line=float(beats_per_line),
        sections=sections, issues=issues, score=density_score(issues),
    )


def report_text(report: Report) -> str:
    """Human-readable report, in Fenrir's coach style."""
    out = [
        f"Density + micro-direction score: {report.score}/100 "
        "(these two checks only -- not a Fenrir score, not a quality prediction)",
        f"BPM: {report.bpm:g}  ·  Delivery: {report.delivery}  ·  "
        f"Beats per line: {report.beats_per_line:g}  ·  Issues: {report.counts}",
        "",
    ]
    worst = report.worst_line
    if worst is not None:
        out.append(
            f"Fastest line: [{worst.section}] line {worst.line_no} -- "
            f"{worst.syllables} syllables, {worst.syllables_per_second:.2f} syl/sec "
            f"({worst.seconds_per_syllable:.2f}s per syllable): {worst.text}"
        )
        out.append("")
    order = ["ERROR", "WARN", "TIP"]
    labels = {"ERROR": "Must fix (will rush or clip)",
              "WARN": "Should fix (hurts delivery)",
              "TIP": "Skill tips"}
    for level in order:
        group = [issue for issue in report.issues if issue.level == level]
        if group:
            out.append(f"{labels[level]}:")
            out.extend(issue.render() for issue in group)
            out.append("")
    if not report.issues:
        out.append("No issues found. Every line fits its beats at this BPM, "
                   "and every parenthetical is within its length limit.")
        out.append("")
    out.append("Next experiment: keep BPM and beats-per-line fixed, render twice, "
               "then change ONE thing -- cut one fast line, or give it more beats -- "
               "and render twice more. One variable at a time is how you learn "
               "what Suno actually does with the extra syllables.")
    return "\n".join(out).rstrip() + "\n"


# ──────────────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────────────

_DEMO_LYRICS = """[Verse 1]
(vocal: eerie female alto, sing-song lullaby cadence)
Hush little baby, don't say a word
Never mind the footsteps you just heard echoing down the hallway in the dark and the cold

[Chorus]
(vocal: eerie female alto, wide reverb)
(instrumental: a very long direction that keeps going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going and going)
The shadows will eat you (with a very long whispered aside that steals the whole line) when you fall asleep
"""


def _demo() -> int:
    print("=== Demo 1: comfortable at 68 BPM, sung ===")
    print(report_text(validate(
        "[Verse 1]\nHush little baby, don't say a word\n"
        "Never mind the footsteps you just heard\n",
        bpm=68, delivery="sung")))
    print("\n=== Demo 2: same idea, rushed at 140 BPM + overlong cues ===")
    print(report_text(validate(_DEMO_LYRICS, bpm=140, delivery="sung")))
    print("\n=== Demo 3: the rushed demo slowed back to 68 BPM ===")
    print(report_text(validate(_DEMO_LYRICS, bpm=68, delivery="sung")))
    return 0


def density_main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate syllable-to-BPM density and parenthetical "
                    "micro-direction length in Suno lyrics.")
    parser.add_argument("--lyrics-file", help="File containing the Lyrics field text.")
    parser.add_argument("--lyrics", help="Lyrics text directly (use \\n for new lines).")
    parser.add_argument("--bpm", type=float, help="Tempo in BPM. Required unless --style gives one.")
    parser.add_argument("--style", help="Style text; its fastest BPM is used if --bpm is absent.")
    parser.add_argument("--style-file", help="File containing Style text (for BPM parsing).")
    parser.add_argument("--delivery", default="sung",
                        choices=sorted(DELIVERY_LIMITS),
                        help="Vocal delivery ceiling (default: sung).")
    parser.add_argument("--beats-per-line", type=float, default=4.0,
                        help="Beats allocated to each lyric line (default: 4, one 4/4 bar).")
    parser.add_argument("--section-beats", default="",
                        help='JSON mapping, e.g. \'{"Chorus": 8}\', overriding beats for matching sections.')
    parser.add_argument("--format", default="text", choices=["text", "json"],
                        help="Output format (default: text).")
    parser.add_argument("--demo", action="store_true", help="Run the built-in demo and exit.")
    args = parser.parse_args(argv)

    if args.demo:
        return _demo()

    lyrics = ""
    if args.lyrics_file:
        lyrics = Path(args.lyrics_file).read_text(encoding="utf-8")
    elif args.lyrics:
        lyrics = args.lyrics.replace("\\n", "\n")
    if not lyrics.strip():
        parser.print_help()
        print("\nError: pass --lyrics-file, --lyrics, or --demo.", file=sys.stderr)
        return 2

    style = args.style
    if args.style_file and not style:
        style = Path(args.style_file).read_text(encoding="utf-8")
    section_beats = None
    if args.section_beats:
        try:
            section_beats = json.loads(args.section_beats)
        except json.JSONDecodeError as exc:
            print(f"Error: --section-beats is not valid JSON: {exc}", file=sys.stderr)
            return 2
    try:
        report = validate(
            lyrics, bpm=args.bpm, style=style, beats_per_line=args.beats_per_line,
            delivery=args.delivery, section_beats=section_beats,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(report.to_json() if args.format == "json" else report.text())
    return 0

# ======================================================================
# SECTION 3: toolkit extras
# ======================================================================

#!/usr/bin/env python3
"""Suno toolkit extras -- generic prompt helpers, adapted from concepts.

This module adds generic prompt helpers that were useful
for Jay's toolkit, rebuilt here in standard-library-only form:

  * weighted style blending with a live Suno Style character count
    (the Mixer idea: blend up to 3 style fragments, trim to 1,000 chars)
  * a vocal-description builder (the Voice idea: quality + delivery +
    personality in prompt-ready words)
  * a scene-to-atmosphere builder (the Vibe idea: a place or moment
    turned into sensory wording -- it deliberately does NOT pick a
    genre for you, because a scene is atmosphere, not a genre)
  * a lyric formatter (the Lyric Formatter idea: raw words -> Suno
    structure tags, a character count against 3,000, [End], and
    repeated-chorus trimming on overflow)
  * a section-structure randomizer (the Song Structure randomizer idea)
  * an arrangement planner (the Arrangement Map idea: bars + BPM ->
    bar ranges and start times)
  * a cross-source consistency check (the lesson from finding two
    tools disagreeing about tempo and key for the
    same song: if two sources disagree, say so instead of trusting one)
  * refinement checks: blank-line section separation and bracket
    tags on their own lines, sparing ! / ALL CAPS and scream-tag
    delivery, duet anchoring in Style + header + full sections,
    section cues kept to about three clauses, and a Variety-Off
    reminder for comparable tests

What is deliberately NOT here, and why
--------------------------------------
* No named-artist imitation. This module blends *style fragments you
  write yourself* (or that Luma generated). It never turns "sound like
  <artist>" into a prompt. Jay's toolkit describes traits, not artists.
* No audio features. Reverse Prompt (audio -> prompt), Sample Pack
  (stems), a reference-matched mastering tool, DJ Deck, and the Multitrack Recorder all
  need audio files, a browser, or a DAW. They cannot be rebuilt as a
  stdlib-only text module, so they are left out, not faked.
* No network, no Suno connection, no audio generation. Output is
  paste-ready text for Suno Custom Mode v6, exactly like the rest of
  the toolkit. Fenrir's rule score and the density checker's timing
  score are still separate checks: run them on anything built here.
  A passing character count is not a listening verdict.

Usage (standalone, Python 3.10+, no installs needed):
    python suno_toolkit_extras.py demo
    python suno_toolkit_extras.py blend --fragment "dark industrial dread, 68 BPM" --weight 70 \\
        --fragment "detuned music box, bowed cello" --weight 30
    python suno_toolkit_extras.py voice --quality whisper --delivery close-mic --tone eerie
    python suno_toolkit_extras.py vibe --scene "an empty house at night, floorboards creaking"
    python suno_toolkit_extras.py format --lyrics-file song.txt
    python suno_toolkit_extras.py arrange --bpm 68 --section "Intro:4" --section "Verse 1:8"
    python suno_toolkit_extras.py structure --seed 7
    python suno_toolkit_extras.py consistency --source "map:76:E minor" --source "session:73:B minor"

Via the packaged toolkit:
    python suno_toolkit.pyz extras <same subcommands>
"""


import argparse
import json
import random
import re
import sys
from dataclasses import dataclass, field

EXTRAS_STYLE_LIMIT = 1000
EXTRAS_LYRICS_SAFE_LIMIT = 3000

# Narrow, conservative contradiction pairs for blending. These are
# only dropped when the *higher-weighted* fragment already kept the
# opposite term; anything subtler (acoustic vs. electronic, bright
# vs. dark) is left alone, because fusions routinely combine those.
CONTRADICTION_PAIRS = (
    ("major key", "minor key"),
    ("fast tempo", "slow tempo"),
    ("instrumental only", "with vocals"),
)

# Generic scene vocabulary. Keys are ordinary words a user might
# write in a scene; values are sensory descriptors, not genre names.
SCENE_WORDS = {
    "night": "night air, low light, long shadows",
    "house": "empty rooms, thin walls, a door that will not stay shut",
    "empty": "absence, stillness, a room holding its breath",
    "creaking": "floorboards creaking under slow weight",
    "floorboards": "floorboards creaking under slow weight",
    "rain": "rain on glass, distant thunder, wet stone",
    "fog": "fog, muffled distance, shapes that do not resolve",
    "cold": "cold air, breath visible, brittle quiet",
    "dark": "darkness, narrowed focus, sound carrying further than sight",
    "lullaby": "a broken lullaby, off-key and too slow",
    "whisper": "whispers at the edge of hearing",
    "stone": "wet stone, cold walls, footsteps that echo too long",
    "footsteps": "footsteps that stop when you stop",
    "static": "static, a signal cutting in and out",
    "sea": "salt air, slow swell, a light that stopped answering",
    "lighthouse": "a light that stopped answering, waves against stone",
}

# A deck of section orders for the structure randomizer. These are
# ordinary song shapes, not copies of any site's deck.
STRUCTURE_DECK = (
    ("Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"),
    ("Intro", "Verse 1", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"),
    ("Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Final Chorus", "Outro"),
    ("Intro", "Verse 1", "Interlude", "Verse 2", "Chorus", "Interlude", "Verse 3", "Breakdown", "Bridge", "Chorus", "Outro"),
    ("Spoken Word", "Verse 1", "Chorus", "Verse 2", "Chorus", "Outro"),
    ("Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Breakdown", "Outro"),
    ("Verse 1", "Verse 2", "Chorus", "Verse 3", "Chorus", "Outro"),
    ("Intro", "Chorus", "Verse 1", "Chorus", "Verse 2", "Bridge", "Chorus", "Outro"),
)

VOICE_PRODUCTION = {
    "whisper": "dry close-mic, almost no reverb",
    "shout": "roomy, pushed into the red",
    "spoken": "dry close-mic, conversational level",
    "sung": "a touch of plate reverb, kept forward in the mix",
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _split_sentences(text: str) -> list[str]:
    """Split a style fragment into clauses.

    Style fragments are usually comma lists as much as sentences, so
    clauses are split on '.', ';', and ','. That is what lets a
    duplicate term (e.g. a key named in both fragments) be spotted
    and dropped instead of repeated.
    """
    parts = [p.strip() for p in re.split(r"[.;,]\s*", text) if p.strip()]
    return parts


def _contradicts(kept: list[str], clause: str) -> str | None:
    """Return the kept clause a new clause contradicts, or None."""
    low = _norm(clause)
    for kept_clause in kept:
        klow = _norm(kept_clause)
        for a, b in CONTRADICTION_PAIRS:
            if (a in klow and b in low) or (b in klow and a in low):
                return kept_clause
    return None


@dataclass
class BlendResult:
    text: str
    chars: int
    limit: int = EXTRAS_STYLE_LIMIT
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"text": self.text, "chars": self.chars, "limit": self.limit,
                "notes": self.notes}


def blend_styles(fragments: list[tuple[str, int]], limit: int = EXTRAS_STYLE_LIMIT) -> BlendResult:
    """Blend up to 3 style fragments by weight, trimmed to `limit` chars.

    Higher-weight fragments win: their clauses are kept first, and a
    lower-weight clause that duplicates or narrowly contradicts an
    already-kept clause is dropped and reported, not silently kept.
    """
    if not fragments:
        raise ValueError("blend_styles needs at least one fragment")
    if len(fragments) > 3:
        raise ValueError("blend_styles blends at most 3 fragments")
    notes: list[str] = []
    ordered = sorted(fragments, key=lambda f: -f[1])
    kept: list[str] = []
    seen: set[str] = set()
    for text, weight in ordered:
        for clause in _split_sentences(text):
            key = _norm(clause)
            if key in seen:
                notes.append(f"Dropped duplicate clause from weight {weight}: {clause}")
                continue
            clash = _contradicts(kept, clause)
            if clash is not None:
                notes.append(
                    f"Dropped contradictory clause from weight {weight} "
                    f"({clause}) -- kept higher-weighted: {clash}")
                continue
            seen.add(key)
            kept.append(clause)
    blended = ", ".join(kept)
    if blended:
        blended += "."
    # Trim from the lowest-weighted end until under the limit.
    while len(blended) > limit and kept:
        dropped = kept.pop()
        notes.append(f"Trimmed to stay under {limit} chars: dropped '{dropped}'")
        blended = ", ".join(kept) + ("." if kept else "")
    notes.insert(0, f"Blended {len(fragments)} fragment(s), "
                    f"{len(blended)}/{limit} characters.")
    return BlendResult(text=blended, chars=len(blended), limit=limit, notes=notes)


def describe_voice(quality: str, delivery: str, tone: str,
                   register: str = "") -> dict:
    """Build a vocal description from traits -- never from an artist name.

    Returns a Style-ready fragment plus a production note. The
    production note is a starting point, the same way a reference
    breakdown is: it describes a treatment, it does not guarantee it.
    """
    parts = [p for p in [quality.strip(), register.strip()] if p]
    voice = " ".join(parts) + " voice" if parts else "voice"
    fragment = f"{voice}, {delivery.strip()} delivery, {tone.strip()} tone."
    production = VOICE_PRODUCTION.get(_norm(delivery), "kept forward in the mix")
    return {"fragment": fragment, "production_note": production,
            "note": "Describe traits, not artists. Paste the fragment into "
                    "Style; keep the production note as a guide, not a fact."}


def vibe_from_scene(scene: str) -> dict:
    """Turn a scene into sensory wording. It does not pick a genre.

    That last point is the lesson from the site test: a scene paired
    itself with the wrong genre, because atmosphere is not genre.
    This returns atmosphere only; the user still chooses genre, tempo,
    and instruments.
    """
    words = re.findall(r"[a-z]+", scene.lower())
    found: list[str] = []
    for word in words:
        desc = SCENE_WORDS.get(word)
        if desc and desc not in found:
            found.append(desc)
    if not found:
        return {"fragment": "",
                "note": "No scene words recognised. Use ordinary place/moment "
                        "words (night, house, rain, fog, stone, static) or "
                        "write the sensory words yourself."}
    fragment = "; ".join(found) + "."
    return {"fragment": fragment,
            "note": "Atmosphere only. Add your own genre, tempo, and "
                    "instruments -- do not let a pairing tool choose them "
                    "for you from a scene alone."}


@dataclass
class FormatResult:
    text: str
    chars: int
    sections: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"text": self.text, "chars": self.chars,
                "sections": self.sections, "notes": self.notes}


def format_lyrics(raw: str, safe_limit: int = EXTRAS_LYRICS_SAFE_LIMIT) -> FormatResult:
    """Tag raw lyrics with Suno structure headers and [End].

    Rules, kept mechanical and predictable:
    * Blank lines separate blocks. With no blank lines, blocks are
      chunked into 4-line stanzas.
    * A block that repeats verbatim (ignoring case/whitespace) is a
      Chorus everywhere it appears; other blocks are Verse 1, 2, ...
    * A first block of 1-2 lines, when there are more blocks after
      it, is labelled [Intro].
    * If the result is over the safe limit, later duplicate Chorus
      blocks are removed (the first Chorus is always kept) until it
      fits, and that trimming is reported.
    """
    lines = [ln.rstrip() for ln in raw.strip().splitlines()]
    blocks: list[list[str]] = []
    current: list[str] = []
    for ln in lines:
        if not ln.strip():
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(ln.strip())
    if current:
        blocks.append(current)
    if len(blocks) == 1 and len(blocks[0]) > 4:
        rows = blocks[0]
        blocks = [rows[i:i + 4] for i in range(0, len(rows), 4)]
    if not blocks:
        raise ValueError("format_lyrics needs at least one lyric line")

    def key(block: list[str]) -> str:
        return "\n".join(_norm(ln) for ln in block)

    counts: dict[str, int] = {}
    for block in blocks:
        counts[key(block)] = counts.get(key(block), 0) + 1

    notes: list[str] = []
    sections: list[str] = []
    rendered: list[tuple[str, list[str]]] = []
    verse_no = 0
    for i, block in enumerate(blocks):
        if i == 0 and len(block) <= 2 and len(blocks) > 2:
            header = "Intro"
        elif counts[key(block)] > 1:
            header = "Chorus"
        else:
            verse_no += 1
            header = f"Verse {verse_no}"
        sections.append(header)
        rendered.append((header, block))

    def render(items: list[tuple[str, list[str]]]) -> str:
        out: list[str] = []
        for header, block in items:
            out.append(f"[{header}]")
            out.extend(block)
            out.append("")
        out.append("[End]")
        return "\n".join(out)

    text = render(rendered)
    # Trim later duplicate choruses on overflow, first Chorus kept.
    if len(text) > safe_limit:
        seen_chorus = False
        kept_items: list[tuple[str, list[str]]] = []
        for header, block in rendered:
            if header == "Chorus":
                if seen_chorus:
                    notes.append("Trimmed a repeated Chorus block to stay "
                                 f"under {safe_limit} characters.")
                    continue
                seen_chorus = True
            kept_items.append((header, block))
        rendered = kept_items
        sections = [h for h, _ in rendered]
        text = render(rendered)
        if len(text) > safe_limit:
            notes.append(f"Still over {safe_limit} characters after trimming "
                         "repeated Choruses: a single block itself is too "
                         "long, so shorten that block before pasting.")
    notes.insert(0, f"Tagged {len(rendered)} section(s), "
                    f"{len(text)}/{safe_limit} characters (safe limit).")
    return FormatResult(text=text, chars=len(text), sections=sections, notes=notes)


def random_structure(seed: int | None = None) -> dict:
    """Pick a section order from the deck. A seed makes it repeatable."""
    rng = random.Random(seed)
    chosen = list(rng.choice(STRUCTURE_DECK))
    return {"sections": chosen,
            "text": "\n".join(f"[{s}]" for s in chosen),
            "note": "A starting shape, not a verdict. Rename, reorder, or "
                    "drop sections to fit the lyrics you actually have."}


def _fmt_time(seconds: float) -> str:
    total = int(round(seconds))
    return f"{total // 60}:{total % 60:02d}"


@dataclass
class ArrangementSection:
    name: str
    bars: int
    bar_start: int
    bar_end: int
    start_seconds: float
    duration_seconds: float

    def to_dict(self) -> dict:
        return {"name": self.name, "bars": self.bars,
                "bar_start": self.bar_start, "bar_end": self.bar_end,
                "start": _fmt_time(self.start_seconds),
                "duration": _fmt_time(self.duration_seconds)}


def plan_arrangement(sections: list[tuple[str, int]], bpm: float,
                     beats_per_bar: int = 4) -> dict:
    """Map sections to bar ranges and start times at a given BPM."""
    if bpm <= 0:
        raise ValueError("BPM must be positive")
    if beats_per_bar <= 0:
        raise ValueError("beats_per_bar must be positive")
    seconds_per_bar = beats_per_bar * 60.0 / bpm
    out: list[ArrangementSection] = []
    bar = 1
    for name, bars in sections:
        if bars <= 0:
            raise ValueError(f"Section {name!r} needs a positive bar count")
        start = (bar - 1) * seconds_per_bar
        out.append(ArrangementSection(name=name, bars=bars, bar_start=bar,
                                      bar_end=bar + bars - 1,
                                      start_seconds=start,
                                      duration_seconds=bars * seconds_per_bar))
        bar += bars
    total_bars = bar - 1
    total_seconds = total_bars * seconds_per_bar
    return {"bpm": bpm, "beats_per_bar": beats_per_bar,
            "sections": [s.to_dict() for s in out],
            "total_bars": total_bars, "total_time": _fmt_time(total_seconds),
            "note": "Planned times assume every bar is played at the stated "
                    "BPM. Suno may stretch, rush, or re-time a section; "
                    "verify by listening, as with the density check."}


def check_consistency(sources: list[tuple[str, str, str]]) -> dict:
    """Flag when sources disagree about tempo or key for one song.

    Input is (label, bpm, key) triples, e.g. ("map", "76", "E minor").
    A disagreement is a warning to cross-check, not proof either
    source is wrong -- but it is proof at least one of them is.
    """
    issues: list[str] = []
    bpms = {b for _, b, _ in sources}
    keys = {k for _, _, k in sources}
    if len(bpms) > 1:
        detail = ", ".join(f"{label}={bpm}" for label, bpm, _ in sources)
        issues.append(f"BPM disagreement: {detail}")
    if len(keys) > 1:
        detail = ", ".join(f"{label}={key}" for label, _, key in sources)
        issues.append(f"Key disagreement: {detail}")
    if not issues:
        issues.append("No disagreement: all sources agree on BPM and key.")
    return {"sources": [{"label": l, "bpm": b, "key": k} for l, b, k in sources],
            "issues": issues}


# ──────────────────────────────────────────────────────────────────────
# Refinement checks -- spacing, punctuation, vocal anchoring, cues.
#
# These are the well-supported community refinements, turned into
# mechanical checks. They are formatting compliance only, like Fenrir:
# a passing score does not predict how a song will sound, and a
# flagged item is a listening question, not a proven failure.
#
# Deliberately NOT turned into rules here:
# * Quotation marks for a different voice, asterisks for sound
#   effects, and stretched spelling as a guaranteed device -- all
#   single or older reports, not consensus, so they are not checked.
# * "Ditch all end punctuation" -- community sources conflict on
#   this, and it contradicts the sparing-exclamation finding, so
#   this checker flags *overuse* of ! and ALL CAPS, not their presence.
# * A blank line below an instrumental header -- that would flag
#   the parenthetical-cue format (a cue line immediately after a
#   header) that Fenrir itself uses, so it is not checked.
# * Parenthetical cues on their own line immediately after a header
#   are NOT flagged as sung directions. Only parentheticals *inside*
#   a sung lyric line are flagged, because those are the ones that
#   risk being sung as words.
# ──────────────────────────────────────────────────────────────────────

_SECTION_STARTS = ("intro", "verse", "chorus", "pre-chorus", "post-chorus",
                   "bridge", "breakdown", "interlude", "outro", "end",
                   "spoken", "instrumental", "final")
_DIRECTION_WORDS = {"guitar", "drums", "drum", "bass", "piano", "keyboard",
                    "synth", "tempo", "bpm", "instrumental", "solo",
                    "reverb", "volume", "loud", "quiet", "beat", "key",
                    "chord", "strings", "violin", "cello", "horn",
                    "brass", "percussion", "mix", "production"}


@dataclass
class RefinementIssue:
    level: str  # ERROR | WARN | TIP
    area: str   # Spacing | Punctuation | Vocals | Section cue | Variety
    message: str
    why: str
    fix: str

    def render(self) -> str:
        icon = {"ERROR": "✖", "WARN": "⚠", "TIP": "➜"}.get(self.level, "·")
        return (f"{icon} [{self.level} · {self.area}] {self.message}\n"
                f"    Why: {self.why}\n"
                f"    Fix: {self.fix}")

    def to_dict(self) -> dict:
        return {"level": self.level, "area": self.area,
                "message": self.message, "why": self.why, "fix": self.fix}


def refine_score(issues: list[RefinementIssue]) -> int:
    """Same costing as Fenrir (25 / 8 / 2), formatting only."""
    cost = {"ERROR": 25, "WARN": 8, "TIP": 2}
    return max(0, 100 - sum(cost.get(i.level, 0) for i in issues))


def _header_inner(line: str) -> str | None:
    """Inner text of a bracket tag that occupies the whole line, else None."""
    stripped = line.strip()
    if stripped.startswith("[") and stripped.endswith("]") and "]" in stripped[1:]:
        return stripped[1:-1].strip()
    return None


def _is_section_header(line: str) -> bool:
    inner = _header_inner(line)
    if inner is None:
        return False
    if _is_command_tag(inner):
        return False
    first = inner.lower().split(":", 1)[0].split("—", 1)[0].strip()
    return any(first.startswith(s) for s in _SECTION_STARTS)


def _is_all_bracket_tags(line: str) -> bool:
    """True if a line is made entirely of bracket tags.

    Innermost [...] groups are stripped repeatedly, so nested
    tags ([Who:[Vocalist: Male],...]) and concatenated tags
    ([Mood: ...][Key: ...]) both count. A sung line, or a tag
    plus lyric text on one line, leaves residue and is False.
    """
    s = line.strip()
    if not s or "[" not in s:
        return False
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\[[^\[\]]*\]", "", s)
    return not s.strip()


def _spec_header_lines(lines: list[str]) -> set[int]:
    """Line indices of a leading spec-sheet header, if any.

    The unified format (version 6) opens the Lyrics field with
    lines made entirely of bracket tags -- a vocal-spec line, an
    [ANCHOR:] gear line, a tagged spec-blocks line -- before the
    first section header. Those lines are global conditioning,
    not section cues, so the cue checks skip them. A lyric sheet
    with no such header yields an empty set, and nothing changes.
    """
    header = set()
    for i, line in enumerate(lines):
        if _is_section_header(line):
            break
        stripped = line.strip()
        if not stripped:
            continue
        # A [Duet: ...] / [Trio: ...] anchor is not a spec-header
        # block: it is the ensemble anchor the vocal checks look
        # for, so it must stay visible to them.
        if stripped.lower().startswith(("[duet", "[trio", "[quartet")):
            continue
        if _is_all_bracket_tags(line):
            header.add(i)
    return header


def _vocal_gender(tag_inner: str) -> str | None:
    """'male' / 'female' / 'duet' for a vocal tag, else None."""
    low = tag_inner.lower()
    if "duet" in low or "both" in low:
        return "duet"
    # Only classify tags that are actually about a voice.
    if not any(w in low for w in ("vocal", "voice", "singer", "sung")):
        return None
    if any(w in low for w in ("female", "alto", "soprano", "mezzo")):
        return "female"
    if any(w in low for w in ("male", "baritone", "tenor")):
        return "male"
    return None


def _check_spacing(lines: list[str]) -> list[RefinementIssue]:
    issues: list[RefinementIssue] = []
    header = _spec_header_lines(lines)
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped == "[End]":
            continue
        # Bracket tag(s) plus sung text on the same line. A
        # spec-header line is all tags by design, so it is not
        # lyrics on a tag line -- the naive tag-strip regex
        # leaves residue on nested tags, which is what used to
        # false-positive here.
        if i not in header and "[" in stripped and "]" in stripped:
            rest = re.sub(r"\[[^\]]*\]", "", stripped).strip()
            if rest:
                issues.append(RefinementIssue(
                    "ERROR", "Spacing",
                    f"Line {i + 1} puts lyrics on the same line as a bracket tag: {stripped!r}.",
                    "A tag on a lyric line risks being sung, or the lyric being read as direction.",
                    "Put the bracket tag on its own line, then the lyrics on the following lines."))
        # Section header with no blank line before it.
        if _is_section_header(line) and i > 0:
            prev = lines[i - 1].strip()
            # The first section header, and a header following a blank
            # line, are fine. Anything else is a missing separator.
            if prev and not _is_section_header(lines[i - 1]):
                # Only flag when the previous line is not itself a
                # header (e.g. a vocal tag line directly above is fine).
                issues.append(RefinementIssue(
                    "WARN", "Spacing",
                    f"Section header on line {i + 1} has no blank line before it: {stripped!r}.",
                    "Without a blank line, sections can run together and vocals can jumble.",
                    "Put a blank line between sections: single line breaks inside a section, a blank line between sections."))
    return issues


def _check_punctuation(lines: list[str]) -> list[RefinementIssue]:
    issues: list[RefinementIssue] = []
    lyric_lines = []
    for line in lines:
        stripped = line.strip()
        if not stripped or _header_inner(line) is not None or stripped == "[End]":
            continue
        if stripped.startswith("(") and stripped.endswith(")"):
            continue  # a parenthetical cue line, not a sung line
        lyric_lines.append(stripped)
    if not lyric_lines:
        return issues
    exclaim = [ln for ln in lyric_lines if ln.endswith("!")]
    if len(exclaim) > 3 or len(exclaim) / len(lyric_lines) > 0.3:
        issues.append(RefinementIssue(
            "WARN", "Punctuation",
            f"{len(exclaim)} of {len(lyric_lines)} lyric lines end with '!'.",
            "Exclamation used sparingly gets noticed; used everywhere it stops meaning anything and everything reads as shouting.",
            "Keep '!' for the lines that must scream, and use plain line breaks for the rest."))
    caps_lines = [ln for ln in lyric_lines
                  if sum(c.isalpha() for c in ln) >= 3
                  and all(not c.isalpha() or c.isupper() for c in ln)]
    if len(caps_lines) > 3 or len(caps_lines) / len(lyric_lines) > 0.3:
        issues.append(RefinementIssue(
            "WARN", "Punctuation",
            f"{len(caps_lines)} of {len(lyric_lines)} lyric lines are in ALL CAPS.",
            "ALL CAPS pushes delivery louder and more intense; overused, it flattens every peak into shouting.",
            "Keep ALL CAPS for key lines or peaks, not whole sections."))
    # Inline parenthetical directions inside a sung line.
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or _header_inner(line) is not None:
            continue
        if stripped.startswith("(") and stripped.endswith(")"):
            continue
        for paren in re.findall(r"\(([^()]*)\)", stripped):
            words = set(re.findall(r"[a-z]+", paren.lower()))
            if words & _DIRECTION_WORDS:
                issues.append(RefinementIssue(
                    "WARN", "Punctuation",
                    f"Line {i + 1} has a direction inside parentheses in a sung line: ({paren}).",
                    "Parentheses in a sung line are read as backing vocals or echoes, so a direction there risks being sung as words.",
                    "Move the direction to a bracket tag on its own line, and keep parentheses for sung backing vocals only."))
                break
    # Scream/growl tags without the delivery that usually lands them.
    # A spec-header line is skipped: its "Fry Scream" is a delivery
    # descriptor in the vocal spec, not a section scream tag, and
    # the lines after it are more header, not sung lines.
    header = _spec_header_lines(lines)
    current_scream = False
    for i, line in enumerate(lines):
        if i in header:
            continue
        stripped = line.strip()
        inner = _header_inner(line)
        if inner is not None and any(w in inner.lower() for w in ("scream", "growl")):
            current_scream = True
            continue
        if _is_section_header(line):
            current_scream = False
            continue
        if current_scream and stripped and not stripped.startswith("("):
            caps = sum(c.isalpha() for c in stripped) >= 3 and all(
                not c.isalpha() or c.isupper() for c in stripped)
            stretched = bool(re.search(r"([aeiouAEIOU])\1{2,}", stripped))
            if not caps and not stretched:
                issues.append(RefinementIssue(
                    "TIP", "Punctuation",
                    f"Scream/growl section line is neither ALL CAPS nor vowel-stretched: {stripped!r}.",
                    "A scream tag alone often does not land; the reported pattern is the tag plus ALL CAPS and/or a stretched vowel.",
                    "Try the line in ALL CAPS, or stretch its key vowel (e.g. AAAAAH), and listen to both takes."))
            current_scream = False
    return issues


def _check_vocals(lines: list[str], style: str = "") -> list[RefinementIssue]:
    issues: list[RefinementIssue] = []
    tags: list[tuple[int, str, str | None]] = []  # (line_no, inner, gender)
    for i, line in enumerate(lines):
        for inner in re.findall(r"\[([^\]]*)\]", line):
            gender = _vocal_gender(inner)
            if gender is not None:
                tags.append((i + 1, inner, gender))
    genders = {g for _, _, g in tags if g in ("male", "female")}
    duet = "duet" in {g for _, _, g in tags} or len(genders) > 1
    if not duet:
        return issues
    # Anchor 1: Style should name the duet.
    if style:
        slow = style.lower()
        style_duet = "duet" in slow or ("male" in slow and "female" in slow)
        if not style_duet:
            issues.append(RefinementIssue(
                "WARN", "Vocals",
                "Lyrics use two voices, but Style does not name a duet or both voices.",
                "A duet that is only labelled in the lyrics is easier for Suno to lose mid-song.",
                "Name it in Style too, e.g. 'duet, male and female voices', before the instruments."))
    # Anchor 2: a duet header near the top of the lyrics.
    # The first five lines after any spec header count as "near
    # the top" -- in a unified track the [Duet:] anchor sits
    # below the header blocks, not in the first five raw lines.
    header = _spec_header_lines(lines)
    top_lines = [ln for i, ln in enumerate(lines) if i not in header][:5]
    first_lines = "\n".join(top_lines).lower()
    if "duet" not in first_lines and "trio" not in first_lines:
        issues.append(RefinementIssue(
            "TIP", "Vocals",
            "No duet or trio header near the top of the lyrics.",
            "A top header is the second anchor for an ensemble, after Style.",
            "Add a header at the very top of the lyrics naming the voices, e.g. [Duet: male and female] or [Trio: low male, female, high tenor]."))
    # Anchor 3: full sections per voice, not line-by-line switching.
    sections: list[list[str | None]] = []
    current: list[str | None] = []
    for i, line in enumerate(lines):
        if i in header:
            # The vocal spec names both voices by design; it is
            # not a section switching voices mid-section.
            continue
        if _is_section_header(line):
            if current:
                sections.append(current)
            current = []
            continue
        for inner in re.findall(r"\[([^\]]*)\]", line):
            gender = _vocal_gender(inner)
            if gender in ("male", "female"):
                current.append(gender)
    if current:
        sections.append(current)
    for section_genders in sections:
        distinct = set(section_genders)
        if len(distinct) > 1:
            issues.append(RefinementIssue(
                "WARN", "Vocals",
                "One section switches between male and female voices inside the section.",
                "Voice consistency breaks most often when switching mid-section; full sections per voice hold better.",
                "Give each section to one voice, and switch voices at a section boundary instead."))
            break
    # Vocal designations without a gender.
    for line_no, inner, gender in tags:
        if gender is None and re.search(r"vocal\s*\d", inner.lower()):
            issues.append(RefinementIssue(
                "TIP", "Vocals",
                f"Vocal designation on line {line_no} names no gender: [{inner}].",
                "A numbered vocal slot without a gender leaves Suno to guess which voice it is.",
                "Name the gender in the tag, e.g. [Vocal 1: female] / [Vocal 2: male]."))
            break
    return issues


def _check_section_cues(lines: list[str]) -> list[RefinementIssue]:
    issues: list[RefinementIssue] = []
    header = _spec_header_lines(lines)
    for i, line in enumerate(lines):
        if i in header:
            # A spec-header block is global conditioning, not a
            # section cue; its length and clause count are the
            # format, not a mistake.
            continue
        inner = _header_inner(line)
        if inner is None:
            continue
        direction = None
        for sep in (":", "—", " - "):
            if sep in inner:
                direction = inner.split(sep, 1)[1].strip()
                break
        if not direction:
            continue
        if len(direction) > 120:
            issues.append(RefinementIssue(
                "WARN", "Section cue",
                f"Section cue on line {i + 1} is {len(direction)} characters: [{inner}].",
                "A very long cue can be ignored, or worse, read as a lyric.",
                "Shorten it, or move the detail to Style and keep the cue to the change itself."))
        clauses = [c.strip() for c in re.split(r"[,;]|\band\b", direction) if c.strip()]
        if len(clauses) > 3:
            issues.append(RefinementIssue(
                "WARN", "Section cue",
                f"Section cue on line {i + 1} has {len(clauses)} clauses: [{inner}].",
                "Section cues land best at about three clauses, most important first.",
                "Keep the three most important clauses, in order, and drop the rest."))
    return issues


def check_refinements(lyrics: str, style: str = "") -> dict:
    """Run spacing, punctuation, vocal, and section-cue checks.

    Returns a dict with a formatting-only score, issue dicts, and
    counts. A high score here is not a musical verdict.
    """
    lines = lyrics.splitlines()
    issues = (_check_spacing(lines) + _check_punctuation(lines)
              + _check_vocals(lines, style) + _check_section_cues(lines))
    counts: dict[str, int] = {"ERROR": 0, "WARN": 0, "TIP": 0}
    for issue in issues:
        counts[issue.level] = counts.get(issue.level, 0) + 1
    return {"score": refine_score(issues),
            "issues": [i.to_dict() for i in issues],
            "counts": counts,
            "note": "Formatting compliance only, like Fenrir. "
                    "A passing score does not predict how a song will sound."}


def variety_issue(variety) -> dict | None:
    """Variety reminder for comparable tests.

    In one community test, Suno kept the Style verbatim on 52 of 54
    takes with Variety Off, but rewrote it on every take at Normal.
    That is a community test, not Suno documentation, so this is a
    reminder, not a rule: if Variety is not Off, a prompt change and
    a Suno rewrite cannot be told apart.
    """
    if variety is None:
        return {"level": "TIP", "area": "Variety",
                "message": "Variety not specified.",
                "why": "Without Variety Off, Suno may rewrite Style, so test takes may not be comparable.",
                "fix": "Set Variety to Off when testing one variable at a time."}
    text = str(variety).strip().lower()
    if text in ("0", "off", "0%"):
        return None
    return {"level": "WARN", "area": "Variety",
            "message": f"Variety is {variety}, not Off.",
            "why": "With Variety on, Suno may rewrite Style, so a change in sound may come from the rewrite, not your prompt change.",
            "fix": "Set Variety to Off when testing one variable at a time."}


def _extras_print_result(title: str, result: dict) -> None:
    print(f"--- {title} ---")
    print(json.dumps(result, indent=2, ensure_ascii=False))


def extras_demo() -> int:
    print("Suno toolkit extras -- demo (generic, no artist names, no audio)\n")
    blend = blend_styles([
        ("dark industrial dread, 68 BPM, minor key", 70),
        ("detuned music box, bowed cello, minor key", 30),
    ])
    print("1. Blend (70/30, duplicate 'minor key' dropped):")
    print(f"   {blend.text}  ({blend.chars}/{blend.limit} chars)")
    for note in blend.notes:
        print(f"   - {note}")
    voice = describe_voice("low", "whisper", "eerie", "male baritone")
    print("\n2. Voice:")
    print(f"   {voice['fragment']}  Production: {voice['production_note']}")
    vibe = vibe_from_scene("an empty house at night, floorboards creaking")
    print("\n3. Vibe (atmosphere only, no genre chosen):")
    print(f"   {vibe['fragment']}")
    formatted = format_lyrics(
        "Hush little baby, don't say a word\n"
        "Mama's gonna buy you a mockingbird\n"
        "Rock-a-bye baby, on the treetop\n"
        "When the wind blows, the cradle will rock\n\n"
        "Sleep now, sleep now, close your eyes\n"
        "The shadows hum a lullaby\n\n"
        "Sleep now, sleep now, close your eyes\n"
        "The shadows hum a lullaby\n")
    print("\n4. Lyric formatter (repeated block -> Chorus, [End] added):")
    print(f"   Sections: {', '.join(formatted.sections)} "
          f"({formatted.chars} chars)")
    print(formatted.text)
    plan = plan_arrangement([("Intro", 4), ("Verse 1", 8), ("Chorus", 8)], bpm=68)
    print("\n5. Arrangement at 68 BPM:")
    for s in plan["sections"]:
        print(f"   {s['name']}: bars {s['bar_start']}-{s['bar_end']}, "
              f"starts {s['start']}, lasts {s['duration']}")
    print(f"   Total: {plan['total_bars']} bars, {plan['total_time']}")
    structure = random_structure(seed=7)
    print("\n6. Random structure (seed 7):")
    print(f"   {' -> '.join(structure['sections'])}")
    consistency = check_consistency([("map", "76", "E minor"),
                                     ("session", "73", "B minor")])
    print("\n7. Consistency check (two sources, same song):")
    for issue in consistency["issues"]:
        print(f"   ! {issue}")
    refine_sample = (
        "[Verse 1] Hush little baby, don't say a word\n"
        "[Chorus]\n"
        "Sleep now!\n"
        "Sleep now!\n"
        "Sleep now!\n"
        "Sleep now!\n"
        "[Vocal 1: female]\n"
        "I walk (guitar solo) down the road\n"
        "[Vocal 2: male]\n"
        "You walk down the road\n"
        "\n[End]")
    refined = check_refinements(refine_sample)
    print(f"\n8. Refinement checks (bad sample, score {refined['score']}/100):")
    for issue in refined["issues"]:
        print(f"   {issue['level']} · {issue['area']}: {issue['message']}")
    return 0


def extras_main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Generic Suno prompt helpers: blend, voice, vibe, "
                    "lyric formatting, arrangement planning, structure, "
                    "and consistency checks. Stdlib only, no Suno connection.")
    parser.add_argument("--json", action="store_true",
                        help="Print machine-readable JSON instead of text.")
    sub = parser.add_subparsers(dest="command")

    p_blend = sub.add_parser("blend", help="Blend style fragments by weight.")
    p_blend.add_argument("--fragment", action="append", default=[],
                         help="A style fragment (repeatable, up to 3).")
    p_blend.add_argument("--weight", action="append", type=int, default=[],
                         help="Weight 0-100 for each fragment, in order.")
    p_blend.add_argument("--limit", type=int, default=EXTRAS_STYLE_LIMIT)

    p_voice = sub.add_parser("voice", help="Build a vocal description.")
    p_voice.add_argument("--quality", required=True)
    p_voice.add_argument("--delivery", required=True)
    p_voice.add_argument("--tone", required=True)
    p_voice.add_argument("--register", default="")

    p_vibe = sub.add_parser("vibe", help="Turn a scene into atmosphere wording.")
    p_vibe.add_argument("--scene", required=True)

    p_fmt = sub.add_parser("format", help="Tag raw lyrics with Suno headers.")
    p_fmt.add_argument("--lyrics", default="")
    p_fmt.add_argument("--lyrics-file", default="")

    p_arr = sub.add_parser("arrange", help="Plan bars and start times.")
    p_arr.add_argument("--bpm", type=float, required=True)
    p_arr.add_argument("--beats-per-bar", type=int, default=4)
    p_arr.add_argument("--section", action="append", default=[],
                       help="NAME:BARS, repeatable, e.g. Intro:4")

    p_struct = sub.add_parser("structure", help="Pick a random section order.")
    p_struct.add_argument("--seed", type=int, default=None)

    p_cons = sub.add_parser("consistency", help="Check BPM/key agreement.")
    p_cons.add_argument("--source", action="append", default=[],
                        help="LABEL:BPM:KEY, repeatable, e.g. map:76:E minor")

    p_ref = sub.add_parser("refine", help="Check spacing, punctuation, vocals, and section cues.")
    p_ref.add_argument("--lyrics", default="")
    p_ref.add_argument("--lyrics-file", default="")
    p_ref.add_argument("--style", default="")
    p_ref.add_argument("--variety", default=None,
                       help="Variety setting, e.g. 0 or Off; warns if not Off.")
    sub.add_parser("demo", help="Run a sample of every extras helper.")

    args = parser.parse_args(argv)
    if args.command == "demo":
        return extras_demo()
    if args.command == "blend":
        if not args.fragment:
            parser.error("blend needs at least one --fragment")
        weights = args.weight or [100] * len(args.fragment)
        if len(weights) != len(args.fragment):
            parser.error("give one --weight per --fragment")
        result = blend_styles(list(zip(args.fragment, weights)), limit=args.limit)
        if args.json:
            _extras_print_result("blend", result.to_dict())
        else:
            print(result.text)
            print(f"({result.chars}/{result.limit} characters)")
            for note in result.notes:
                print(f"- {note}")
    elif args.command == "voice":
        result = describe_voice(args.quality, args.delivery, args.tone, args.register)
        if args.json:
            _extras_print_result("voice", result)
        else:
            print(result["fragment"])
            print(f"Production: {result['production_note']}")
    elif args.command == "vibe":
        result = vibe_from_scene(args.scene)
        if args.json:
            _extras_print_result("vibe", result)
        else:
            print(result["fragment"] or "(no scene words recognised)")
            print(result["note"])
    elif args.command == "format":
        raw = args.lyrics
        if args.lyrics_file:
            with open(args.lyrics_file, encoding="utf-8") as fh:
                raw = fh.read()
        result = format_lyrics(raw)
        if args.json:
            _extras_print_result("format", result.to_dict())
        else:
            print(result.text)
            print(f"Sections: {', '.join(result.sections)} "
                  f"({result.chars} chars)")
            for note in result.notes:
                print(f"- {note}")
    elif args.command == "arrange":
        sections: list[tuple[str, int]] = []
        for item in args.section:
            name, _, bars = item.rpartition(":")
            if not name or not bars.isdigit():
                parser.error(f"bad --section {item!r}, use NAME:BARS")
            sections.append((name, int(bars)))
        result = plan_arrangement(sections, args.bpm, args.beats_per_bar)
        if args.json:
            _extras_print_result("arrange", result)
        else:
            for s in result["sections"]:
                print(f"{s['name']}: bars {s['bar_start']}-{s['bar_end']}, "
                      f"starts {s['start']}, lasts {s['duration']}")
            print(f"Total: {result['total_bars']} bars, {result['total_time']}")
    elif args.command == "structure":
        result = random_structure(args.seed)
        if args.json:
            _extras_print_result("structure", result)
        else:
            print(result["text"])
    elif args.command == "consistency":
        sources: list[tuple[str, str, str]] = []
        for item in args.source:
            parts = item.split(":", 2)
            if len(parts) != 3:
                parser.error(f"bad --source {item!r}, use LABEL:BPM:KEY")
            sources.append((parts[0], parts[1], parts[2]))
        result = check_consistency(sources)
        if args.json:
            _extras_print_result("consistency", result)
        else:
            for issue in result["issues"]:
                print(f"- {issue}")
    elif args.command == "refine":
        raw = args.lyrics
        if args.lyrics_file:
            with open(args.lyrics_file, encoding="utf-8") as fh:
                raw = fh.read()
        if not raw.strip():
            parser.error("refine needs --lyrics or --lyrics-file")
        result = check_refinements(raw, style=args.style)
        var = variety_issue(args.variety)
        if var is not None:
            # Variety is a setting, not a lyric, so it is reported
            # separately and does not change the lyric score.
            result = dict(result)
            result["variety"] = var
        if args.json:
            _extras_print_result("refine", result)
        else:
            print(f"Refinement formatting score: {result['score']}/100 "
                  "(formatting compliance only)")
            if not result["issues"]:
                print("No refinement issues found.")
            for issue in result["issues"]:
                print(f"{issue['level']} · {issue['area']}: {issue['message']}")
                print(f"    Why: {issue['why']}")
                print(f"    Fix: {issue['fix']}")
            if var is not None:
                print(f"{var['level']} · {var['area']}: {var['message']}")
    else:
        # No subcommand: show the demo, the same way `demo` does.
        if args.command is None:
            return extras_demo()
        parser.print_help()
    return 0

# ======================================================================
# SECTION 4: prompt engine (structured construction)
# ======================================================================

#!/usr/bin/env python3
"""Suno prompt engine -- build a prompt from a structured spec.

This is the construction front end for the rest of the toolkit.
Fenrir coaches a finished prompt, the density checker scores
singability at a tempo, and the refinement checker scores
formatting. This module does the step before all of that: it
takes a structured song spec and assembles Style, Exclude, and
Lyrics in the order and shape those checkers expect, enforcing
the prompting rules Jay has settled on by listening, instead of
leaving them to be fixed afterwards.

Rules enforced here (all of them are also checked, not just
asserted, by the validation report at the end):

* Style order: Genre/Tempo -> Vocals -> Instrumentation/Rhythm
  -> Arrangement -> Production -> Ending. Front-loaded: genre,
  tempo, and vocal identity come first, inside the first 25 words.
* Style target under 850 characters, hard cap 1,000. Trimming
  drops production descriptors first, then arrangement, then the
  ending -- never genre, vocal identity, or the lead instruments
  silently, and every drop is reported.
* At most 2 genres, at most 2 moods, at most 5 instruments named
  in Style, each with a role phrase (what sound it makes, not
  just its name). Extra instruments are not thrown away: they
  are reported as available for section cues only.
* Conductor mode (spec "conductor": true, added 2026-10-30):
  Style target 500-750 characters -- long enough for 5
  instruments with roles, short of the 1,000 hard cap, and
  under the 750 ceiling past which Style gets muddy by ear
  (Jay, 2026-11-21). A Style under 500 is reported as a note,
  not trimmed or padded.
  Lyrics safe zone 4,000 characters (hard cap still 5,000),
  because section-by-section bracket commands eat characters.
  Vocals are treated as an instrument like any other: named
  in Style with a sound, and called / dismissed per section
  with bracket commands, exactly like cellos or drums.
  A section may carry up to 3 bracket commands, each one
  instrument + one action + one role, on its own line:
  "[Cellos enter, low drone]", "[Drums drop out]",
  "[Vocals enter, gang-chant, shouted]".
  A section may also carry a mood, rendered as its own
  parenthetical line, e.g. "(mood: raw, building)", because
  Jay's model is: [brackets] = instrument commands, when and
  how; (parentheses) on their own line = emotional direction.
  A parenthetical inside a sung line is still not used here,
  because Suno can sing it as backing text. Dismissal works
  by absence: an instrument leaves when the next section
  stops naming it (plus a "drop out" command if you want it
  explicit), not by a negative in Style, which Suno cannot
  reliably follow -- negatives stay in Exclude only.
* Unified mode (spec "unified": true, added 2026-11-21): the
  merged style from the Ironbound A/B test. The Lyrics field
  opens with a spec-sheet header -- a vocal spec line
  ([Who: ...][Delivery: ...][Processing: ...][Rap: ...]
  [Advanced: ...][Example: ...]), a gear ANCHOR line
  ([ANCHOR: guitar, pickups, amps; bass; drums; orchestra]),
  and a tagged spec-blocks line ([Mood: ...][Key: ...]
  [Tempo: ...][Structure: ...][Instrumentation: ...]
  [Sound Design: ...][Dynamics: ...][Production: ...]
  [Cinematic Quality: ...]) -- and conductor staging runs
  the sections underneath it (cue lines, bracket commands,
  mood lines, per-section vocals). Style names the same gear
  anchors briefly, in the instrument role phrases, so Style
  and Lyrics reinforce one rig instead of saying different
  things: Style says what the rig is, Lyrics say how it
  behaves. Unified Lyrics target is under 4,700 characters,
  leaving about 300 spare of the 5,000 hard cap; Style keeps
  the 500-750 conductor target. The refinement checker
  exempts the header blocks from its cue checks, because a
  header is global conditioning, not a section cue.
* One section cue carries at most 5 descriptors, most important
  first, and is trimmed to about 120 characters by dropping
  descriptors from the end. A cue is never put in a section
  header (that is what the refinement checker warns about); it
  goes on its own parenthetical line right after the header,
  starting with a cue word: instrumental:, vocal:, or foley:.
* Lyrics are separated by a blank line between sections.
  Bracket tags go on their own line, never on the same line as
  a lyric. Parentheses are for sung text only -- echoes and
  backing vocals. Direction goes in brackets, or in a cue line
  after a header. Inline parenthetical directions inside a sung
  line are reported by the validation report, not invented here.
* Foley and nature sounds are bracket cues on their own line,
  placed exactly where the sound should land, because that local
  cue is what steers the model at that point in the song.
* Duets are anchored in three places when two voices are used:
  Style names the duet or both voices, a [Duet: ...] header is
  put at the very top of the lyrics, and each section gets one
  voice only -- voices switch at section boundaries, never
  mid-section. Numbered designations such as [Vocal 1: female]
  pass; a designation with no gender is reported.
* Punctuation is left exactly as the user wrote it. This module
  does not add exclamation marks or ALL CAPS; the refinement
  checker reports overuse (more than 3 ! lines, or more than
  30% of lyric lines) so the user can cut it themselves.
* [End] is always added. If an Outro section exists and has no
  terminal phrase, a direction cue "(instrumental: full stop,
  the track ends)" is added to it -- a direction cue, not a
  lyric line, and reported as added. No lyric line is ever
  invented, changed, or reworded here. If a spec section has
  no Outro at all, that is reported as a note, not fixed by
  inventing one.
* Exclude Styles is cleaned separately: duplicates dropped,
  and anything already present in Style dropped and reported,
  because a word in both fields fights itself. Negatives stay
  in Exclude only, never in Style.
* Settings default to Variety 0 for testing, because at any
  other Variety Suno may rewrite the Style before generating,
  which makes one-variable listening tests meaningless. The
  user can still set Style Influence, Weirdness, and Max Mode.

What this module does NOT do: it does not connect to Suno, it
does not generate audio, it does not turn an artist name into
a prompt, and it does not guarantee how a prompt will sound.
Its validation report runs Fenrir, density, and refinement
checks on the built prompt; a passing report is rule
compliance, not a listening verdict. Density is scored for
one delivery for the whole song; if sections mix deliveries
(sung verses, whispered bridge), that mix is reported as a
limitation, because the density checker scores one delivery
at a time.

Standard library only. No network, no audio.

Spec format (a plain dict, also accepted as JSON for the CLI):

    {
      "title": "Song title",
      "genres": ["dark horror"],            # at most 2
      "tempo_bpm": 68,
      "moods": ["ominous"],                 # at most 2
      "vocal": "female alto vocal",        # or "duet, male and female voices"
      "instruments": ["detuned music box", "bowed cello", "sub-bass throb"],
      "production": ["cold", "distant"],
      "arrangement": "verse chorus structure",  # optional
      "ending": "abrupt ending",            # optional
      "exclude": ["cheerful", "guitar"],
      "delivery": "sung",                   # sung | spoken | whisper | rap
      "settings": {"variety": 0, "style_influence": 75,
                   "weirdness": 25, "max_mode": true},
      "sections": [
        {"header": "Verse 1",
         "vocal": "Vocal 1: female",       # optional, per section
         "cue": ["detuned music box", "sparse"],  # at most 5
         "cue_kind": "instrumental",       # instrumental | vocal | foley
         "commands": ["Cellos enter, low drone"],  # conductor: at most 3
         "mood": "raw, building",         # conductor: own () line
         "foley": "wolf howl",            # optional, bracket cue
         "lines": ["First lyric line.", "Second lyric line."]}
      ],
      "conductor": true,                # optional, Style 500-750,
                                        # Lyrics safe 4,000, see above
      "unified": true,                  # optional, implies conductor
                                        # staging plus a spec-sheet
                                        # header; Lyrics target 4,700
      "vocal_spec": {"who": ["Vocalist: Male", ...],
                     "delivery": [...], "processing": [...],
                     "rap": [...], "advanced": [...],
                     "example": [...]},  # unified only
      "anchor": "PRS Custom 24, ...; ...",  # unified only
      "spec_blocks": {"mood": "...", "key": "...",
                      "tempo": "...", "structure": "...",
                      "instrumentation": "...",
                      "sound_design": "...", "dynamics": "...",
                      "production": "...",
                      "cinematic_quality": "..."},  # unified only
    }

A cue may also be given as a single string, split on commas.
A foley value may be given as a full bracket inner, e.g.
"Nature sound: wolf howl", or as a bare sound, e.g. "wolf howl",
which becomes "[Nature sound: wolf howl]".
"""


import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Caps taken from the checkers this builder is designed to satisfy.
ENGINE_STYLE_SOFT_LIMIT = 850
ENGINE_STYLE_LIMIT = 1000
ENGINE_LYRICS_SAFE_LIMIT = 3000
ENGINE_MAX_GENRES = 2
ENGINE_MAX_MOODS = 2
ENGINE_MAX_STYLE_INSTRUMENTS = 5
ENGINE_MAX_CUE_DESCRIPTORS = 5
ENGINE_CUE_CHAR_LIMIT = 120
# Conductor mode (Jay, 2026-10-30): Style 500-750, Lyrics safe 4,000.
# The Style ceiling dropped from 800 to 750 in version 6: past 750,
# Style gets muddy by ear (Jay, 2026-11-21, Ironbound listening).
ENGINE_CONDUCTOR_STYLE_MIN = 500
ENGINE_CONDUCTOR_STYLE_SOFT_LIMIT = 750
ENGINE_CONDUCTOR_LYRICS_SAFE_LIMIT = 4000
# Unified mode (Jay, 2026-11-21): Lyrics are used nearly to the
# 5,000 hard cap, leaving about 300 spare -- the spec-sheet header
# plus conductor staging takes real room, and cutting it to 4,000
# would cut the header that makes the vocal land.
ENGINE_UNIFIED_LYRICS_SOFT_LIMIT = 4700
ENGINE_MAX_COMMANDS_PER_SECTION = 3
ENGINE_TERMINAL_PHRASES = ("full stop", "track ends", "song ends", "ends here")


# ---------------------------------------------------------------------------
# Spec objects
# ---------------------------------------------------------------------------

@dataclass
class PromptEngineSection:
    header: str
    lines: list[str] = field(default_factory=list)
    vocal: str = ""
    cue: list[str] = field(default_factory=list)
    cue_kind: str = "instrumental"
    commands: list[str] = field(default_factory=list)
    mood: str = ""
    foley: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "PromptEngineSection":
        cue = data.get("cue", [])
        if isinstance(cue, str):
            cue = [c.strip() for c in cue.split(",") if c.strip()]
        commands = data.get("commands", [])
        if isinstance(commands, str):
            commands = [commands]
        lines = [str(line).strip() for line in data.get("lines", [])]
        return cls(
            header=str(data.get("header", "")).strip(),
            lines=[line for line in lines if line],
            vocal=str(data.get("vocal", "")).strip(),
            cue=[str(c).strip() for c in cue if str(c).strip()],
            cue_kind=str(data.get("cue_kind", "instrumental")).strip() or "instrumental",
            commands=[str(c).strip() for c in commands if str(c).strip()],
            mood=str(data.get("mood", "")).strip(),
            foley=str(data.get("foley", "")).strip(),
        )


@dataclass
class PromptEngineSpec:
    title: str = ""
    genres: list[str] = field(default_factory=list)
    tempo_bpm: float | None = None
    moods: list[str] = field(default_factory=list)
    vocal: str = ""
    instruments: list[str] = field(default_factory=list)
    production: list[str] = field(default_factory=list)
    arrangement: str = ""
    ending: str = ""
    exclude: list[str] = field(default_factory=list)
    delivery: str = "sung"
    conductor: bool = False
    # Unified mode (version 6): spec-sheet header above conductor
    # staging. vocal_spec maps section name ("who", "delivery",
    # "processing", "rap", "advanced", "example") to a list of
    # "Label: value" strings, or is one preformatted line string.
    # anchor is the gear line's inner text; spec_blocks maps block
    # name ("mood", "key", "tempo", "structure",
    # "instrumentation", "sound_design", "dynamics", "production",
    # "cinematic_quality") to a string or a list of descriptors.
    unified: bool = False
    vocal_spec: dict | str = field(default_factory=dict)
    anchor: str = ""
    spec_blocks: dict = field(default_factory=dict)
    settings: dict = field(default_factory=dict)
    sections: list[PromptEngineSection] = field(default_factory=list)
    # "paren" (default, Jay's listening-calibrated format): cue lines
    # like (instrumental: ...). "bracket": [Instrumental: ...], the
    # community rule that instructions belong in brackets. A/B both.
    cue_style: str = "paren"
    # Ensemble support (2026-11-24): a custom top header for more
    # than a duet, e.g. "Trio: low male, female, high tenor". When
    # set, it replaces the auto [Duet: male and female] header.
    ensemble_header: str = ""
    # Suno v6.1 duration (2026-12-17): the "describe your song"
    # field accepts a track length. Accepts "3:45", total seconds
    # (225), or {"minutes": 3, "seconds": 45}. Rendered at the very
    # start of Style as "duration three minutes 45 seconds".
    duration: object = None

    @classmethod
    def from_dict(cls, data: dict) -> "PromptEngineSpec":
        def _list(key: str) -> list[str]:
            value = data.get(key, [])
            if isinstance(value, str):
                value = [value]
            return [str(v).strip() for v in value if str(v).strip()]

        tempo = data.get("tempo_bpm")
        return cls(
            title=str(data.get("title", "")).strip(),
            genres=_list("genres"),
            tempo_bpm=float(tempo) if tempo is not None else None,
            moods=_list("moods"),
            vocal=str(data.get("vocal", "")).strip(),
            instruments=_list("instruments"),
            production=_list("production"),
            arrangement=str(data.get("arrangement", "")).strip(),
            ending=str(data.get("ending", "")).strip(),
            exclude=_list("exclude"),
            delivery=str(data.get("delivery", "sung")).strip() or "sung",
            conductor=bool(data.get("conductor", False)),
            unified=bool(data.get("unified", False)),
            vocal_spec=(dict(data.get("vocal_spec", {}) or {})
                        if not isinstance(data.get("vocal_spec"), str)
                        else str(data.get("vocal_spec", "")).strip()),
            anchor=str(data.get("anchor", "")).strip(),
            spec_blocks=dict(data.get("spec_blocks", {}) or {}),
            settings=dict(data.get("settings", {}) or {}),
            sections=[PromptEngineSection.from_dict(s)
                      for s in data.get("sections", [])],
            cue_style=("bracket" if str(data.get("cue_style", "paren")).strip().lower()
                       in ("bracket", "brackets") else "paren"),
            ensemble_header=str(data.get("ensemble_header", "")).strip(),
            duration=data.get("duration"),
        )


@dataclass
class PromptEngineResult:
    style: str
    exclude: str
    lyrics: str
    settings: dict
    notes: list[str] = field(default_factory=list)
    # Validation is filled in by engine_validate_prompt(); it needs
    # Fenrir / density / refinement functions, which live in the
    # other toolkit modules and are passed in, so this module stays
    # importable on its own.
    validation: dict | None = None

    def text(self) -> str:
        parts = []
        if self.settings.get("title"):
            parts.append(f"Title: {self.settings['title']}")
        parts.append(f"Style: {self.style}")
        parts.append(f"Exclude Styles: {self.exclude or '(none)'}")
        parts.append("")
        parts.append(self.lyrics)
        parts.append("")
        parts.append(
            "Settings: model v6, Variety "
            f"{self.settings.get('variety', 0)}, Style Influence "
            f"{self.settings.get('style_influence', 75)}, Weirdness "
            f"{self.settings.get('weirdness', 25)}, Max Mode "
            f"{'ON' if self.settings.get('max_mode', True) else 'OFF'}"
        )
        if self.notes:
            parts.append("")
            parts.append("Notes (what was trimmed, dropped, or added):")
            for note in self.notes:
                parts.append(f"  - {note}")
        if self.validation:
            parts.append("")
            parts.append("Validation:")
            for key in ("fenrir", "density", "refinement", "craft", "variety"):
                value = self.validation.get(key)
                if value:
                    parts.append(f"  - {key}: {value}")
            craft_notes = self.validation.get("craft_details") or []
            if craft_notes:
                parts.append("")
                parts.append("Craft notes (songwriting conventions; deliberate breaks are fine):")
                for item in craft_notes:
                    parts.append(f"  - {item['level']} · {item['area']}"
                                 f"{' [' + item['section'] + ']' if item['section'] else ''}: "
                                 f"{item['message']}")
                    parts.append(f"      Fix: {item['fix']}")
        return "\n".join(parts)

    def markdown(self) -> str:
        """Copy-paste Markdown version of the same prompt.

        This is the user-facing output format: each paste-ready
        field in its own labelled code block, so it can be
        copied field-by-field into Suno Custom Mode, and the
        whole file can be saved and reused. The fun line at
        the top is deliberate -- a finished track should feel
        finished, not like a log dump.
        """
        title = self.settings.get("title") or "Untitled track"
        parts = []
        parts.append(f"# {title}")
        parts.append("")
        parts.append("Here ya go! 🤖 beep boop beep — all done!")
        parts.append("")
        parts.append("Copy each block into its Suno Custom Mode field.")
        parts.append("")
        parts.append("## Style of Music")
        parts.append("")
        parts.append("```text")
        parts.append(self.style)
        parts.append("```")
        parts.append("")
        parts.append("## Exclude Styles")
        parts.append("")
        parts.append("```text")
        parts.append(self.exclude or "(none)")
        parts.append("```")
        parts.append("")
        parts.append("## Lyrics")
        parts.append("")
        parts.append("```text")
        parts.append(self.lyrics)
        parts.append("```")
        parts.append("")
        parts.append("## Settings")
        parts.append("")
        parts.append(
            f"- Model: Suno v6, Custom Mode\n"
            f"- Variety: {self.settings.get('variety', 0)}\n"
            f"- Style Influence: {self.settings.get('style_influence', 75)}\n"
            f"- Weirdness: {self.settings.get('weirdness', 25)}\n"
            f"- Max Mode: {'ON' if self.settings.get('max_mode', True) else 'OFF'}"
        )
        if self.notes:
            parts.append("")
            parts.append("## Notes")
            parts.append("")
            for note in self.notes:
                parts.append(f"- {note}")
        if self.validation:
            parts.append("")
            parts.append("## Validation")
            parts.append("")
            for key in ("fenrir", "density", "refinement", "craft", "variety"):
                value = self.validation.get(key)
                if value:
                    parts.append(f"- {key}: {value}")
            craft_notes = self.validation.get("craft_details") or []
            if craft_notes:
                parts.append("")
                parts.append("### Craft notes")
                parts.append("")
                for item in craft_notes:
                    where = f" [{item['section']}]" if item["section"] else ""
                    parts.append(f"- **{item['level']} · {item['area']}**{where}: "
                                 f"{item['message']} *Fix:* {item['fix']}")
            parts.append("")
            parts.append(
                "Scores are checks, not a listening verdict. "
                "Listen to both takes before judging.")
        return "\n".join(parts) + "\n"


def engine_to_markdown(result: PromptEngineResult) -> str:
    """Return the Markdown copy-paste version of an engine result."""
    return result.markdown()


# ---------------------------------------------------------------------------
# Small helpers (all names engine-prefixed, to avoid collisions when
# this module is concatenated into the complete file)
# ---------------------------------------------------------------------------

def _engine_clean_list(values: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        key = value.strip().lower()
        if key and key not in seen:
            seen.add(key)
            out.append(value.strip())
    return out


def _engine_header_name(header: str) -> str:
    header = header.strip()
    if header.startswith("[") and header.endswith("]"):
        header = header[1:-1].strip()
    return header


def _engine_is_duet(spec: PromptEngineSpec) -> bool:
    low = spec.vocal.lower()
    if "duet" in low:
        return True
    genders: set[str] = set()
    for section in spec.sections:
        text = section.vocal.lower()
        # Word boundaries matter here: "female" contains "male" as
        # a substring, so a plain substring check would call every
        # female section a duet. Check female first, with \b.
        if re.search(r"\b(female|alto|soprano|mezzo)\b", text):
            genders.add("female")
        elif re.search(r"\b(male|baritone|tenor)\b", text):
            genders.add("male")
    return len(genders) > 1


def _engine_vocal_line(vocal: str) -> str:
    """A per-section vocal designation, as its own bracket line."""
    vocal = vocal.strip()
    if not vocal:
        return ""
    if vocal.startswith("[") and vocal.endswith("]"):
        return vocal
    low = vocal.lower()
    if low.startswith(("vocal", "voice", "singer")):
        return f"[{vocal}]"
    return f"[Vocal: {vocal}]"


def _engine_foley_line(foley: str) -> str:
    foley = foley.strip()
    if not foley:
        return ""
    if foley.startswith("[") and foley.endswith("]"):
        return foley
    if ":" in foley:
        return f"[{foley}]"
    return f"[Nature sound: {foley}]"


def _engine_command_lines(section: PromptEngineSection,
                          notes: list[str]) -> list[str]:
    """Conductor bracket commands, at most 3 per section, own lines.

    One command = one instrument (vocals count as one) + one
    action + one role, in plain words: "Cellos enter, low drone".
    No pipes, colons, or code-like syntax -- Suno reads words,
    not a syntax, and a bracket line is never sung, so the
    command itself cannot leak into a lyric.
    """
    commands = section.commands[:ENGINE_MAX_COMMANDS_PER_SECTION]
    if len(section.commands) > ENGINE_MAX_COMMANDS_PER_SECTION:
        notes.append(
            f"Section '{section.header}': commands trimmed from "
            f"{len(section.commands)} to "
            f"{ENGINE_MAX_COMMANDS_PER_SECTION} "
            f"(dropped: {', '.join(section.commands[ENGINE_MAX_COMMANDS_PER_SECTION:])})."
        )
    out: list[str] = []
    for command in commands:
        command = command.strip()
        if not command:
            continue
        if command.startswith("[") and command.endswith("]"):
            out.append(command)
        else:
            out.append(f"[{command}]")
    return out


def _engine_mood_line(section: PromptEngineSection, cue_style: str = "paren") -> str:
    """Conductor mood: its own parenthetical line, never inline.

    A parenthetical inside a sung line can be sung as backing
    text, so mood lives on its own line after the header,
    where the checkers treat it as a cue, not a lyric.
    """
    mood = section.mood.strip()
    if not mood:
        return ""
    if mood.startswith("(") and mood.endswith(")"):
        if cue_style == "bracket":
            return f"[Mood: {mood[1:-1].strip()}]"
        return mood
    if cue_style == "bracket":
        return f"[Mood: {mood}]"
    return f"(mood: {mood})"


def _engine_cue_line(section: PromptEngineSection, notes: list[str],
                     cue_style: str = "paren") -> str:
    """One parenthetical cue line, at most 5 descriptors, ~120 chars."""
    descriptors = section.cue[:ENGINE_MAX_CUE_DESCRIPTORS]
    if len(section.cue) > ENGINE_MAX_CUE_DESCRIPTORS:
        notes.append(
            f"Section '{section.header}': cue trimmed from "
            f"{len(section.cue)} descriptors to "
            f"{ENGINE_MAX_CUE_DESCRIPTORS} "
            f"(dropped: {', '.join(section.cue[ENGINE_MAX_CUE_DESCRIPTORS:])})."
        )
    kind = section.cue_kind.strip().lower() or "instrumental"
    if kind not in ("instrumental", "vocal", "foley"):
        kind = "instrumental"
    # Drop from the end (lowest priority first) until it fits.
    while len(descriptors) > 1:
        text = f"({kind}: {', '.join(descriptors)})"
        if len(text) <= ENGINE_CUE_CHAR_LIMIT:
            break
        notes.append(
            f"Section '{section.header}': cue descriptor "
            f"'{descriptors[-1]}' dropped to keep the cue to about "
            f"{ENGINE_CUE_CHAR_LIMIT} characters."
        )
        descriptors = descriptors[:-1]
    if not descriptors:
        return ""
    if cue_style == "bracket":
        label = {"instrumental": "Instrumental", "vocal": "Vocal",
                 "foley": "Sound effect"}[kind]
        return f"[{label}: {', '.join(descriptors)}]"
    return f"({kind}: {', '.join(descriptors)})"



_MINUTE_WORDS = ["zero", "one", "two", "three", "four", "five", "six",
                 "seven", "eight", "nine", "ten", "eleven", "twelve"]


def _engine_duration_phrase(duration) -> str:
    """Render a spec duration as Suno v6.1 Style text.

    Accepts "3:45", total seconds (225 or "225"), or a dict with
    minutes/seconds. Returns e.g. "duration three minutes 45
    seconds", or "" when no usable duration was supplied. Minutes
    are spelled out (Fenrir's format, 2026-12-17); seconds stay
    numeric. A whole-minute length omits the seconds.
    """
    minutes = seconds = None
    if isinstance(duration, dict):
        minutes = duration.get("minutes")
        seconds = duration.get("seconds", 0)
    elif isinstance(duration, (int, float)):
        minutes, seconds = divmod(int(duration), 60)
    elif isinstance(duration, str) and duration.strip():
        text = duration.strip()
        if ":" in text:
            m, _, sec = text.partition(":")
            try:
                minutes, seconds = int(m), int(sec)
            except ValueError:
                return ""
        elif text.isdigit():
            minutes, seconds = divmod(int(text), 60)
        else:
            return ""
    if minutes is None:
        return ""
    try:
        minutes, seconds = int(minutes), int(seconds or 0)
    except (TypeError, ValueError):
        return ""
    if minutes < 0 or seconds < 0 or (minutes == 0 and seconds == 0):
        return ""
    minutes += seconds // 60
    seconds %= 60
    minute_word = (_MINUTE_WORDS[minutes] if minutes < len(_MINUTE_WORDS)
                   else str(minutes))
    minute_label = "minute" if minutes == 1 else "minutes"
    phrase = f"duration {minute_word} {minute_label}"
    if seconds:
        phrase += f" {seconds} second" + ("s" if seconds != 1 else "")
    return phrase


def _engine_build_style(spec: PromptEngineSpec, notes: list[str],
                        soft_limit: int = ENGINE_STYLE_SOFT_LIMIT) -> str:
    """Style in Fenrir order, front-loaded, trimmed toward soft_limit."""
    genres = _engine_clean_list(spec.genres)
    if len(genres) > ENGINE_MAX_GENRES:
        notes.append(
            f"Genres trimmed from {len(genres)} to {ENGINE_MAX_GENRES} "
            f"(kept: {', '.join(genres[:ENGINE_MAX_GENRES])}; "
            f"dropped: {', '.join(genres[ENGINE_MAX_GENRES:])})."
        )
        genres = genres[:ENGINE_MAX_GENRES]
    moods = _engine_clean_list(spec.moods)
    if len(moods) > ENGINE_MAX_MOODS:
        notes.append(
            f"Moods trimmed from {len(moods)} to {ENGINE_MAX_MOODS} "
            f"(kept: {', '.join(moods[:ENGINE_MAX_MOODS])}; "
            f"dropped: {', '.join(moods[ENGINE_MAX_MOODS:])})."
        )
        moods = moods[:ENGINE_MAX_MOODS]
    instruments = _engine_clean_list(spec.instruments)
    style_instruments = instruments[:ENGINE_MAX_STYLE_INSTRUMENTS]
    if len(instruments) > ENGINE_MAX_STYLE_INSTRUMENTS:
        notes.append(
            f"Instruments in Style capped at "
            f"{ENGINE_MAX_STYLE_INSTRUMENTS} "
            f"(kept: {', '.join(style_instruments)}; the rest are "
            "available for section cues only: "
            f"{', '.join(instruments[ENGINE_MAX_STYLE_INSTRUMENTS:])})."
        )

    # Part 1: Genre/Tempo, with mood folded in so the opening
    # already carries the feel, not just a label.
    genre_tempo = ", ".join(genres + moods)
    if spec.tempo_bpm is not None:
        bpm = spec.tempo_bpm
        bpm_text = f"{bpm:g} BPM"
        genre_tempo = f"{genre_tempo}, {bpm_text}" if genre_tempo else bpm_text
    parts: list[str] = []
    # Part 0 (v6.1): duration first, never trimmed away.
    duration_phrase = _engine_duration_phrase(spec.duration)
    if duration_phrase:
        parts.append(duration_phrase)
    if genre_tempo:
        parts.append(genre_tempo)
    # Part 2: Vocals.
    if spec.vocal:
        parts.append(spec.vocal)
    # Part 3: Instrumentation/Rhythm.
    if style_instruments:
        parts.append(", ".join(style_instruments))
    # Part 4: Arrangement (optional, first to be trimmed).
    arrangement = spec.arrangement.strip()
    # Part 5: Production.
    production = _engine_clean_list(spec.production)
    # Part 6: Ending (optional, trimmed before production).
    ending = spec.ending.strip()

    def _join(with_arrangement: bool, with_production: list[str],
              with_ending: bool) -> str:
        all_parts = list(parts)
        if with_arrangement and arrangement:
            all_parts.append(arrangement)
        if with_production:
            all_parts.append(", ".join(with_production))
        if with_ending and ending:
            all_parts.append(ending)
        return ", ".join(p for p in all_parts if p)

    style = _join(True, production, True)
    if len(style) > soft_limit and ending:
        notes.append(f"Style over {soft_limit} characters: ending dropped from Style.")
        style = _join(True, production, False)
    while len(style) > soft_limit and production:
        notes.append(
            f"Style over {soft_limit} characters: production descriptor "
            f"'{production[-1]}' dropped."
        )
        production = production[:-1]
        style = _join(True, production, False)
    if len(style) > soft_limit and arrangement:
        notes.append(f"Style over {soft_limit} characters: arrangement dropped from Style.")
        style = _join(False, production, False)
    if len(style) > ENGINE_STYLE_LIMIT:
        notes.append(
            f"Style is still {len(style)} characters, over the 1,000 "
            "hard cap, after trimming production, arrangement, and "
            "ending. Shorten genre, vocal, or instrument wording; "
            "nothing further was cut silently."
        )
    return style


def _engine_build_exclude(spec: PromptEngineSpec, style: str,
                          notes: list[str]) -> str:
    style_low = style.lower()
    kept: list[str] = []
    for item in _engine_clean_list(spec.exclude):
        if item.lower() in style_low:
            notes.append(
                f"Exclude item '{item}' dropped: it already appears "
                "in Style, and a word in both fields fights itself."
            )
            continue
        kept.append(item)
    return ", ".join(kept)


_UNIFIED_VOCAL_SPEC_ORDER = ("who", "delivery", "processing", "rap",
                             "advanced", "example")
_UNIFIED_SPEC_BLOCK_ORDER = (
    ("mood", "Mood"), ("key", "Key"), ("tempo", "Tempo"),
    ("structure", "Structure"), ("instrumentation", "Instrumentation"),
    ("sound_design", "Sound Design"), ("dynamics", "Dynamics"),
    ("production", "Production"),
    ("cinematic_quality", "Cinematic Quality"),
)


def _engine_vocal_spec_line(vocal_spec) -> str:
    """Render the unified vocal-spec header line, or "".

    A dict maps section name to a list of "Label: value" strings
    (a bare string becomes a bare tag); a string is used verbatim
    as the whole preformatted line.
    """
    if isinstance(vocal_spec, str):
        return vocal_spec.strip()
    if not isinstance(vocal_spec, dict) or not vocal_spec:
        return ""
    parts = []
    for key in _UNIFIED_VOCAL_SPEC_ORDER:
        items = vocal_spec.get(key)
        if not items:
            continue
        if isinstance(items, str):
            items = [items]
        rendered = []
        for item in items:
            item = str(item).strip()
            if not item:
                continue
            rendered.append(item if item.startswith("[") else f"[{item}]")
        if rendered:
            # The Example section concatenates its per-section
            # items with no separator, as in the original
            # spec-sheet format; other sections separate items
            # with commas.
            sep = "" if key == "example" else ","
            parts.append(f"[{key.title()}:" + sep.join(rendered) + "]")
    # Any extra sections the caller supplied, in their own order.
    for key, items in vocal_spec.items():
        if key in _UNIFIED_VOCAL_SPEC_ORDER:
            continue
        if isinstance(items, str):
            items = [items]
        rendered = [f"[{str(i).strip()}]" for i in items if str(i).strip()]
        if rendered:
            parts.append(f"[{str(key).title()}:" + ",".join(rendered) + "]")
    return "".join(parts)


def _engine_anchor_line(anchor: str) -> str:
    """Render the unified gear ANCHOR line, or ""."""
    anchor = (anchor or "").strip()
    if not anchor:
        return ""
    if anchor.startswith("["):
        return anchor
    return f"[ANCHOR: {anchor}]"


def _engine_spec_blocks_line(spec_blocks: dict) -> str:
    """Render the unified tagged spec-blocks line, or "".

    Blocks render in a fixed order (Mood first, Cinematic Quality
    last) so two builds of the same spec are byte-identical.
    """
    if not isinstance(spec_blocks, dict) or not spec_blocks:
        return ""
    parts = []
    seen = set()
    for key, label in _UNIFIED_SPEC_BLOCK_ORDER:
        value = spec_blocks.get(key)
        if value is None:
            continue
        seen.add(key)
        if isinstance(value, (list, tuple)):
            value = ", ".join(str(v).strip() for v in value if str(v).strip())
        value = str(value).strip()
        if value:
            parts.append(f"[{label}: {value}]")
    for key, value in spec_blocks.items():
        if key in seen:
            continue
        if isinstance(value, (list, tuple)):
            value = ", ".join(str(v).strip() for v in value if str(v).strip())
        value = str(value).strip()
        if value:
            parts.append(f"[{str(key).replace('_', ' ').title()}: {value}]")
    return "".join(parts)


def _engine_build_lyrics(spec: PromptEngineSpec, notes: list[str]) -> str:
    blocks: list[str] = []
    if spec.unified:
        # Unified header first: the spec sheet is global
        # conditioning, so it sits above everything, including
        # the duet anchor and the first section.
        header = _engine_vocal_spec_line(spec.vocal_spec)
        if header:
            blocks.append(header)
        anchor = _engine_anchor_line(spec.anchor)
        if anchor:
            blocks.append(anchor)
        spec_blocks = _engine_spec_blocks_line(spec.spec_blocks)
        if spec_blocks:
            blocks.append(spec_blocks)
        if not (header or anchor or spec_blocks):
            notes.append(
                "Unified mode is on but no vocal_spec, anchor, or "
                "spec_blocks were supplied, so no spec-sheet header "
                "was built; the lyrics are conductor staging only."
            )
    duet = _engine_is_duet(spec)
    if spec.ensemble_header:
        # A custom ensemble header (e.g. a trio) replaces the auto
        # duet header: the track has more than two voices, and the
        # duet line would misdesignate it.
        blocks.append(f"[{spec.ensemble_header}]")
    elif duet:
        # Anchor 2 for a duet: a header at the very top naming
        # both voices. This is a bracket line on its own, not a
        # section header, so it does not start a section.
        blocks.append("[Duet: male and female]")
    for section in spec.sections:
        header = _engine_header_name(section.header)
        if not header:
            notes.append("A section with no header was skipped.")
            continue
        lines: list[str] = [f"[{header}]"]
        # Cue first, so the Outro terminal cue (below) lands in
        # the [Outro] section itself under Fenrir's parser, which
        # treats any bracket line as a new section header.
        cue_line = _engine_cue_line(section, notes, spec.cue_style)
        if cue_line:
            lines.append(cue_line)
        if header.lower() == "outro":
            body = " ".join(lines + section.lines).lower()
            if not any(phrase in body for phrase in ENGINE_TERMINAL_PHRASES):
                terminal = ("[Instrumental: full stop, the track ends]"
                            if spec.cue_style == "bracket"
                            else "(instrumental: full stop, the track ends)")
                lines.append(terminal)
                notes.append(
                    "Outro had no terminal phrase, so the direction "
                    f"cue '{terminal}' "
                    "was added to it, right after the header. "
                    "No lyric line was added."
                )
        lines.extend(_engine_command_lines(section, notes))
        vocal_line = _engine_vocal_line(section.vocal)
        if vocal_line:
            lines.append(vocal_line)
        mood_line = _engine_mood_line(section, spec.cue_style)
        if mood_line:
            lines.append(mood_line)
        if section.foley:
            lines.append(_engine_foley_line(section.foley))
        lines.extend(section.lines)
        blocks.append("\n".join(lines))
    if not blocks:
        notes.append("No sections were supplied, so the lyrics are empty.")
    lyrics = "\n\n".join(blocks)
    if lyrics:
        lyrics += "\n\n[End]"
    else:
        lyrics = "[End]"
    # Delivery mix limitation, for the validation report.
    delivery = (spec.delivery or "sung").strip().lower()
    if delivery not in ("sung", "spoken", "whisper", "rap"):
        notes.append(
            f"Delivery '{spec.delivery}' is not one of "
            "sung/spoken/whisper/rap, so density was scored as 'sung'."
        )
    return lyrics


def build_prompt_engine(spec: PromptEngineSpec | dict) -> PromptEngineResult:
    """Build Style, Exclude, Lyrics, and settings from a spec.

    Accepts a PromptEngineSpec or a plain dict in the spec format
    documented at the top of this module. Never changes a lyric
    line; trimming only ever drops Style descriptors, cue
    descriptors, genres, moods, instruments-in-Style, or Exclude
    items, and every drop is listed in result.notes.
    """
    if isinstance(spec, dict):
        spec = PromptEngineSpec.from_dict(spec)
    notes: list[str] = []
    if not spec.sections:
        notes.append("No sections supplied.")
    # Unified mode implies conductor staging (Style target,
    # commands, moods); it adds the spec-sheet header on top.
    conductor_mode = spec.conductor or spec.unified
    if conductor_mode:
        style = _engine_build_style(
            spec, notes, soft_limit=ENGINE_CONDUCTOR_STYLE_SOFT_LIMIT)
        mode_name = "Unified" if spec.unified else "Conductor"
        if len(style) < ENGINE_CONDUCTOR_STYLE_MIN:
            notes.append(
                f"{mode_name} Style is {len(style)} characters, under "
                f"the {ENGINE_CONDUCTOR_STYLE_MIN}-"
                f"{ENGINE_CONDUCTOR_STYLE_SOFT_LIMIT} target. Add a "
                "role phrase for each instrument (what sound it "
                "makes) to reach the target; nothing was padded."
            )
        if spec.unified:
            lyrics_safe = ENGINE_UNIFIED_LYRICS_SOFT_LIMIT
        else:
            lyrics_safe = ENGINE_CONDUCTOR_LYRICS_SAFE_LIMIT
    else:
        style = _engine_build_style(spec, notes)
        lyrics_safe = ENGINE_LYRICS_SAFE_LIMIT
    exclude = _engine_build_exclude(spec, style, notes)
    lyrics = _engine_build_lyrics(spec, notes)
    if len(lyrics) > lyrics_safe:
        if spec.unified:
            notes.append(
                f"Lyrics are {len(lyrics)} characters, over the "
                f"{lyrics_safe:,} unified target (hard cap 5,000, "
                "leaving less than 300 spare). Trim the spec-blocks "
                "line first -- it carries the most words per idea -- "
                "not the sung lines."
            )
        else:
            notes.append(
                f"Lyrics are {len(lyrics)} characters, over the "
                f"{lyrics_safe:,} safe zone (hard cap 5,000). Consider "
                "the split approach: generate the first half, then "
                "Extend with the rest, rather than cutting lyrics here."
            )
    settings_in = spec.settings or {}
    settings = {
        "title": spec.title,
        "model": "v6",
        "variety": settings_in.get("variety", 0),
        "style_influence": settings_in.get("style_influence", 75),
        "weirdness": settings_in.get("weirdness", 25),
        "max_mode": settings_in.get("max_mode", True),
    }
    if settings["variety"] not in (0, "0", "Off", "off", None):
        notes.append(
            "Variety is not 0/Off. For a listening test, set it to "
            "0 so Suno does not rewrite the Style before generating."
        )
    return PromptEngineResult(
        style=style, exclude=exclude, lyrics=lyrics,
        settings=settings, notes=notes,
    )


def engine_validate_prompt(result: PromptEngineResult, spec: PromptEngineSpec,
                           fenrir_review, fenrir_score, fenrir_report,
                           density_validate, density_report_text,
                           refinement_check, refinement_variety) -> PromptEngineResult:
    """Run Fenrir, density, and refinement checks on a built prompt.

    The checker functions are passed in (rather than imported)
    so this module stays importable on its own, and so the
    complete file can pass its own renamed copies. Returns the
    same result object, with .validation filled in.
    """
    delivery = (spec.delivery or "sung").strip().lower()
    if delivery not in ("sung", "spoken", "whisper", "rap"):
        delivery = "sung"
    fenrir_issues = fenrir_review(result.style, result.exclude,
                                  result.lyrics, None)
    fenrir_text = f"{fenrir_score(fenrir_issues)}/100 (rule compliance only)"
    density = density_validate(result.lyrics, bpm=spec.tempo_bpm,
                               style=result.style or None,
                               delivery=delivery)
    refined = refinement_check(result.lyrics, style=result.style)
    variety = refinement_variety(result.settings.get("variety"))
    result.validation = {
        "fenrir": fenrir_text,
        "fenrir_issues": [
            f"{i.level} · {i.area}: {i.message}" for i in fenrir_issues
        ],
        "density": f"{density.score}/100 (singability at tempo only)",
        "density_issues": [
            f"{i.level} · {i.section}: {i.message}" for i in density.issues
        ],
        "refinement": f"{refined['score']}/100 (formatting only)",
        "refinement_issues": [
            f"{i['level']} · {i['area']}: {i['message']}"
            for i in refined["issues"]
        ],
        "variety": (f"{variety['level']} · {variety['area']}: "
                     f"{variety['message']}") if variety else "Variety 0/Off.",
    }
    return result


# ---------------------------------------------------------------------------
# Demos (original demo lyrics, not Jay's locked song)
# ---------------------------------------------------------------------------

def _engine_horror_spec() -> dict:
    return {
        "title": "The House Keeps Whispering",
        "genres": ["dark horror"],
        "tempo_bpm": 68,
        "moods": ["ominous"],
        "vocal": "female alto vocal, whispered",
        "instruments": ["detuned music box", "bowed cello",
                        "sub-bass throb", "waterphone"],
        "production": ["cold", "distant"],
        "arrangement": "verse chorus structure",
        "ending": "abrupt ending",
        "exclude": ["cheerful", "upbeat", "guitar", "major key"],
        "delivery": "whisper",
        "settings": {"variety": 0, "style_influence": 75,
                     "weirdness": 25, "max_mode": True},
        "sections": [
            {"header": "Intro",
             "cue": ["detuned music box", "sparse"],
             "foley": "wolf howl",
             "lines": []},
            {"header": "Verse 1",
             "vocal": "Vocal 1: female",
             "cue": ["bowed cello", "low", "scratchy"],
             "lines": ["The house is quiet, but the walls still hum.",
                        "Something in the hallway taps a slow, soft drum."]},
            {"header": "Chorus",
             "cue": ["sub-bass throb", "heavy"],
             "lines": ["Do not answer when it calls your name.",
                        "The house keeps whispering just the same."]},
            {"header": "Outro",
             "cue": ["all instruments cut out", "sudden"],
             "lines": ["Sweet dreams."]},
        ],
    }


def _engine_duet_spec() -> dict:
    return {
        "title": "Two Voices in the Dark",
        "genres": ["dark ballad"],
        "tempo_bpm": 72,
        "moods": ["haunting"],
        "vocal": "duet, male and female voices",
        "instruments": ["piano", "strings"],
        "production": ["close", "intimate"],
        "exclude": ["cheerful", "drum kit"],
        "delivery": "sung",
        "settings": {"variety": 0},
        "sections": [
            {"header": "Verse 1",
             "vocal": "Vocal 1: female",
             "cue": ["piano", "soft"],
             "lines": ["I left a light on in the hall for you.",
                        "It burned all night, and still it burned through."]},
            {"header": "Verse 2",
             "vocal": "Vocal 2: male",
             "cue": ["strings", "low"],
             "lines": ["I heard your step outside the door at dawn.",
                        "I called your name, and then the sound was gone."]},
            {"header": "Outro",
             "lines": ["Good night."]},
        ],
    }


def _engine_conductor_spec() -> dict:
    """Conductor demo: the caveman club instrumental, staged.

    Same track as the 2026-10-30 club mix, rebuilt with
    conductor mode: 5 instruments with role phrases in Style
    (500-750 characters), bracket commands per section, and a
    mood line per section. No sung lines; vocals are simply
    never called, and stay in Exclude.
    """
    return {
        "title": "Caveman Rave - Conductor Club Mix",
        "genres": ["primal techno"],
        "tempo_bpm": 128,
        "moods": [],
        "vocal": "drum-led instrumental",
        "instruments": [
            "deep cellos groan low and lead the drop with a dark, bowed hook",
            "log drums pound a primal stomp in the unga-bunga rhythm",
            "heavy sub-bass drops hard under the kick and shakes the floor",
            "four-on-the-floor kick drives the club pulse nonstop",
            "filtered cellos shimmer in the breakdown, thin and distant",
        ],
        "production": ["raw", "cavernous", "club mix", "wide stereo field"],
        "arrangement": "build drop structure with a stripped breakdown and a bigger second drop",
        "ending": "abrupt ending on a log-drum slam and a boulder smash",
        "exclude": ["vocals", "singing", "chanting", "choir", "whispering",
                    "autotune", "electric guitar", "piano", "violin", "brass",
                    "smooth pop", "flute", "didgeridoo", "wind instruments"],
        "delivery": "sung",
        "conductor": True,
        "settings": {"variety": 0, "style_influence": 75,
                     "weirdness": 30, "max_mode": True},
        "sections": [
            {"header": "Intro",
             "cue": ["log drums", "sub-bass hum", "sparse"],
             "commands": ["Log drums enter, primal stomp",
                          "Sub-bass enter, low hum"],
             "mood": "raw, sparse",
             "foley": "Sound effect: campfire crackle, rocks banging"},
            {"header": "Build 1",
             "cue": ["deep cellos", "rising", "four-on-the-floor kick"],
             "commands": ["Cellos enter, low drone",
                          "Kick enter, four-on-the-floor"],
             "mood": "building, tense",
             "foley": "Sound effect: clubs pounding stone"},
            {"header": "Drop 1",
             "cue": ["log drums", "deep cellos", "sub-bass drop", "unga-bunga rhythm"],
             "commands": ["All instruments, full power"],
             "mood": "heavy, euphoric"},
            {"header": "Breakdown",
             "cue": ["filtered cellos", "sub-bass hum", "sparse"],
             "commands": ["Drums drop out", "Kick drop out",
                          "Cellos solo, filtered"],
             "mood": "quiet, distant",
             "foley": "Sound effect: single slow exhale"},
            {"header": "Build 2",
             "cue": ["rising", "log drums", "four-on-the-floor kick"],
             "commands": ["Drums enter, primal stomp",
                          "Kick enter, four-on-the-floor"],
             "mood": "rising"},
            {"header": "Drop 2",
             "cue": ["log drums", "deep cellos", "sub-bass drop", "unga-bunga rhythm", "full power"],
             "commands": ["All instruments, full power"],
             "mood": "maximum, heavy"},
            {"header": "Outro",
             "cue": ["log-drum slam", "boulder smash", "full stop, the track ends"]},
        ],
    }


def _engine_unified_spec() -> dict:
    """Unified demo: Ironbound, the 2026-11-21 A/B test song.

    The same design as the shared spec-sheet file, with original
    lyrics: male melodic metalcore, clean + fry at 55/45, D minor,
    150 BPM, Intro -> Verse -> Pre-Chorus -> Chorus -> Break ->
    Final Chorus -> Outro. The spec-sheet header (vocal spec,
    gear ANCHOR, tagged spec blocks) sits above conductor staging,
    and Style names the same gear briefly in the instrument role
    phrases, so both fields reinforce one rig. In the listening
    test, the spec-sheet version alone beat the conductor version
    on vocal range; the unified build keeps that header and adds
    the staging back. (Jay also found the song fit "indie grunge"
    as the Style genre better than "metalcore" on one generation;
    the demo keeps the design as built -- genre is one word to
    change at the top of the spec.)
    """
    return {
        "title": "Ironbound",
        "genres": ["metalcore"],
        "tempo_bpm": 150,
        "moods": ["defiant"],
        "vocal": "male tenor-baritone melodic metalcore vocal, "
                 "full-bodied clean with dense fry scream reinforcement",
        "instruments": [
            "downtuned PRS Custom 24 through EVH 5150III chugs hard "
            "with fast palm-muted figures",
            "lead electric guitar sustains dissonant clusters over the chug",
            "Fender Precision bass through Ampeg SVT rumbles low above sub pressure",
            "DW Collector's drums drive violent kick and blunt snare",
            "low strings and brass swell dark beneath the guitars",
        ],
        "production": ["organic", "raw-edged", "wide stereo field",
                       "low drone carries underneath the entire track"],
        "arrangement": "restrained verse rising to colossal chorus, "
                       "negative-space break, maximum final chorus, "
                       "abrupt unresolved ending",
        "ending": "abrupt ending, immediate cut, unresolved",
        "exclude": ["female vocals", "choir", "autotune", "rap",
                    "spoken word", "triumphant release", "clean pop",
                    "synth pads"],
        "delivery": "sung",
        "conductor": True,
        "unified": True,
        "vocal_spec": {
            "who": ["Vocalist: Male",
                    "Vocal Range: Tenor/Baritone Hybrid",
                    "Lead + BGVs"],
            "delivery": [
                "Vocal Style: Melodic Metalcore",
                "Clean Tone: Full-Bodied, Controlled, Dry Natural Grain",
                "Harsh Style: Fry Scream",
                "Scream Texture: Dense Mid-Range Closure, Compressed Edge",
                "Register: Low-Mid Verse Residency, Rising Mixed "
                "Coordination on Chorus Peaks",
                "Articulation: Hard Consonant Attacks, Deliberate Word "
                "Separation, Sustained Vowels Under Increasing Closure",
            ],
            "processing": [
                "Auto-Tune: Light/Minimal",
                "Double: Selective Chorus Doubles, Slightly Misaligned "
                "Harsh Reinforcement",
                "Harmony: Sparse Low Unison Stacks, Dissonant Final "
                "Chorus Undersupport",
                "Reverb: Tight Dark Plate, Longer Decay Only on "
                "Sustained Hook Words",
            ],
            "rap": ["Rap Flow: None", "Rhyme Density: N/A"],
            "advanced": [
                "Harsh/Clean Ratio: 55/45",
                "Dynamics: Restrained Low Clean Onset to Abrupt "
                "High-Pressure Expansion",
                "Breathing: Audible Recovery and Controlled Intake Preserved",
                "Vibrato: Near-Absent, Late-Phrase Instability Only",
                "Pitch Behavior: Controlled Micro-Instability on Exposed Sustains",
                "Transitions: Clean Tone Gradually Contaminated by Fry "
                "Before Full Harsh Entry",
                "Harsh Behavior: Dense Closure, Narrowed Vowels, Abrupt Releases",
                "Peak Behavior: Increased Closure and Forward Resonance "
                "Rather Than Added Weight",
                "Release Behavior: Selected Words End in Dry Fry Abrasion "
                "or Sudden Closure",
            ],
            "example": [
                "Verse: low-mid clean, restrained pressure, hard "
                "consonants, near-motionless pitch center",
                "Pre-Chorus: clean develops fry contamination as pressure rises",
                "Chorus: full mixed clean with dense fry reinforcement, "
                "sustained title phrase destabilizes near release",
                "Final Line: exposed clean onset progressively closes "
                "into sustained mid-range fry",
            ],
        },
        "anchor": "PRS Custom 24, Seymour Duncan JB/59, EVH 5150III 100S "
                  "+ Mesa Dual Rectifier; Fender Precision Bass + Ampeg "
                  "SVT-CL; DW Collector's Maple drums + Zildjian K Custom; "
                  "cellos, double basses",
        "spec_blocks": {
            "mood": "defiant, mournful, oppressive, monumental, "
                    "no triumphant release",
            "key": "D minor, low-register gravity, chromatic tension, "
                   "minor2/tritone friction, unresolved pressure",
            "tempo": "150 BPM, firm backbeat, hard rhythmic stops",
            "structure": "near-empty opening, restrained verse, rising "
                         "pre-chorus, colossal chorus, negative-space break, "
                         "maximum final chorus, abrupt unresolved aftermath",
            "instrumentation": "ultra-low distorted guitars, aggressive pick "
                               "attack, fast palm-muted figures, hard rhythmic "
                               "stops, raw chord impact, sustained dissonant "
                               "clusters, string scrape and amp feedback, "
                               "distorted bass above sub pressure, enormous "
                               "acoustic drums, violent kick, deep toms, blunt "
                               "snare, low strings, restrained choir texture, "
                               "industrial impacts, bowed metal",
            "sound_design": "physical sub pressure, metallic groans, low "
                            "drones, amp noise, decaying feedback, orchestral "
                            "tension clusters, corrupted impact tails, "
                            "structural silence",
            "dynamics": "narrow restrained verse, violent chorus expansion, "
                        "exposed lyric dropouts, maximum final chorus without "
                        "celebratory lift",
            "production": "organic heavy-band foundation, violent transients, "
                          "wide raw-edged guitars, stable vocal center, "
                          "separated kick/bass, orchestra surrounds guitars, "
                          "deliberate imperfections, controlled peak saturation",
            "cinematic_quality": "wounded intimacy expanding into apocalyptic "
                                 "scale, grief through mass and pressure, "
                                 "terminal rather than victorious",
        },
        "settings": {"variety": 0, "style_influence": 75,
                     "weirdness": 25, "max_mode": True},
        "sections": [
            {"header": "Intro",
             "cue": ["low drone", "single guitar harmonic", "amp noise"],
             "commands": ["Guitars enter, single harmonic"],
             "mood": "near-empty, tense"},
            {"header": "Verse 1",
             "vocal": "male clean, restrained, low-mid",
             "cue": ["restrained clean", "sparse guitar attacks", "bass floor"],
             "commands": ["Bass enter, low floor", "Drums enter, restrained kick"],
             "mood": "restrained, tense",
             "lines": ["Steel in my hands", "Fire in my chest",
                       "They can push me down", "I won't break yet"]},
            {"header": "Pre-Chorus",
             "vocal": "male clean, fry contamination rising",
             "cue": ["forceful kick", "guitars accelerate", "pressure rising"],
             "commands": ["Drums enter, forceful",
                          "Guitars accelerate, repeated attacks"],
             "mood": "rising, urgent",
             "lines": ["Steel in my hands", "Fire in my chest"]},
            {"header": "Chorus",
             "vocal": "male mixed clean, fry reinforcement",
             "cue": ["full distorted guitars", "palm-muted figures", "colossal"],
             "commands": ["All instruments, full power",
                          "Strings enter, low swell"],
             "mood": "colossal, defiant",
             "lines": ["Ironbound", "We don't break", "We don't bend",
                       "We don't run"]},
            {"header": "Break",
             "cue": ["band cuts", "feedback", "sub decay"],
             "commands": ["Band drop out", "Guitars feedback, decay"],
             "mood": "negative space, exposed"},
            {"header": "Final Chorus",
             "vocal": "male mixed clean, fry reinforcement",
             "cue": ["maximum mass", "full drums", "title destabilizes"],
             "commands": ["All instruments, maximum power"],
             "mood": "maximum, defiant",
             "lines": ["Ironbound", "We stand tall", "We don't fall",
                       "Not this time"]},
            {"header": "Outro",
             "cue": ["immediate cut", "exposed vocal release",
                     "unresolved decay"]},
        ],
    }


def engine_demo() -> int:
    for name, spec in (("Horror demo", _engine_horror_spec()),
                       ("Duet demo", _engine_duet_spec()),
                       ("Conductor demo", _engine_conductor_spec()),
                       ("Unified demo", _engine_unified_spec())):
        result = build_prompt_engine(spec)
        print(f"=== {name} ===")
        print(result.text())
        print()
    return 0


def engine_main(argv=None) -> int:
    """CLI: engine demo | engine build --spec-file spec.json [--output out.txt] [--md out.md]"""
    if argv is None:
        argv = sys.argv[1:]
    if not argv or argv[0] == "demo":
        return engine_demo()
    if argv[0] != "build":
        print("Usage: engine {demo|build --spec-file spec.json "
              "[--output out.txt] [--md out.md]}")
        return 2
    parser = argparse.ArgumentParser(description="Build a Suno prompt from a JSON spec.")
    parser.add_argument("--spec-file", required=True)
    parser.add_argument("--output", default="")
    parser.add_argument("--md", default="",
                        help="Also write a copy-paste Markdown file for download.")
    args = parser.parse_args(argv[1:])
    spec_data = json.loads(Path(args.spec_file).read_text(encoding="utf-8"))
    result = build_prompt_engine(spec_data)
    print(result.text())
    if args.output:
        Path(args.output).write_text(result.text(), encoding="utf-8")
        print(f"\nWrote {args.output}")
    if args.md:
        Path(args.md).write_text(result.markdown(), encoding="utf-8")
        print("\nHere ya go! 🤖 beep boop beep — all done!")
        print(f"Wrote {args.md} (save this one -- it is the copy-paste version)")
    return 0

# ======================================================================
# SECTION 5: character voice creator
# ======================================================================

#!/usr/bin/env python3
"""Suno character voice creator -- build a reusable voice, once.

A character voice is not one good prompt. It is a recipe you
repeat, exactly, every track: the same vocal wording in Style,
the same bracket string in every section, the same carrier,
the same exclusions, the same structure laws. When any of
those drift, Suno hears a different singer. This module locks
them down, so the voice can be reused by the prompt engine
without being retyped -- and retyped differently -- each time.

What a voice is, here (all fields optional except a name and
some way to describe the voice):

* register: explicit, e.g. "bass-baritone", "low contralto".
  Never "baritone" alone: on Suno that tends to render high,
  so the creator warns about it instead of silently changing it.
* timbre, delivery, pace, mic, dynamic ceiling: the sound.
  Delivery is one of spoken / sung / whispered-sung /
  half-sung / murmured, or the user's own words.
* modes: the same singer in different moments. A default mode
  plus, say, a quiet mode, a murmur mode, a broadcast mode.
  Each mode gets one canonical bracket string, reused exactly.
* carrier: the sound that never leaves -- pub ambience, a
  furnace hum, a booth hum. This is Carrier Law in profile
  form: a spoken or whispered track with no carrier collapses.
* genres, tempo, exclusions, laws, filter words: the rest of
  the profile. Laws are a checklist, not prompt text. Filter
  words are words the creator warns about (e.g. naming an
  accent directly, when describing its sound works better).

Why this helps bracket instructions, specifically:

* A bracket command is only useful if it is the same string
  every time. "[Vocal: male bass-baritone, grumbling, spoken
  word]" in every section is one voice. "male baritone" in
  Verse 1, "booming caveman" in the Chorus, "gruff voice" in
  the Bridge is three voices.
* Vocals are treated as an instrument, exactly like cellos
  or drums in conductor mode: named in Style with a sound,
  called with a bracket command, dismissed by not naming
  them in the next section (plus an explicit "[Vocals drop
  out]" if you want it). A voice preset plugs straight into
  an engine spec: vocal = style_vocal, sections vocal =
  mode bracket, commands = vocal enter / drop out, exclude
  = profile exclusions.
* Duets are two voices, not one voice with two labels.
  Build each voice separately, with different registers and
  timbres, and let the engine's duet anchoring (Style names
  both, top header, one voice per section) keep them apart.

Negative handling, because profiles written for Suno (not
for Fenrir) often contain negatives:

* Fenrir's rule is: negatives live in Exclude only, never in
  Style. A Style phrase containing "not", "never", "without"
  gets a WARN, and -- worse -- naming a sound in Style can
  summon it, even under a negative.
* So when a mode's suno_language contains a negative clause,
  the creator does not copy it verbatim into the Style
  phrase. It handles it by kind, and reports every change:
  - "never louder than mezzo-piano" -> dynamic ceiling
    "at mezzo-piano" (positive phrasing, ceiling kept).
  - "not velvet smooth", "not young" -> the remainder goes
    to Exclusions ("velvet smooth", "young voice"), and the
    clause leaves Style.
  - "not sung" -> dropped, because delivery already says
    spoken; it carries no extra information.
  - Any other negative clause -> dropped from Style, noted,
    and not silently added to Exclude, because "never
    pushes" does not name a sound to exclude.
  This is a heuristic, not a perfect parser, and every move
  is listed in notes so the user can undo it.

Profile conversion:

* ``voices convert --profile-file angus.json`` reads the
  Angus / Umbra / Deacon profile format (voice_modes with
  suno_language, standard_exclusions, tempo_range, default
  genres, signatures / ambient carrier, architectural laws)
  and returns the same VoiceProfile a trait-built voice
  would. No profile file is modified, and no character is
  invented: conversion only rearranges what is already in
  the file, with the negative handling above applied to its
  suno_language strings.
* The creator does not turn an artist name into a voice, and
  it does not generate audio. It builds prompt text.

Standard library only. No network, no Suno connection.

Spec format for ``voices build`` (a plain dict, also JSON):

    {
      "name": "Mara",
      "register": "low contralto",
      "gender": "female",
      "timbre": ["smoky", "husky"],
      "delivery": "whispered-sung",
      "pace": "extremely slow",
      "mic": "extreme close-mic, very dry",
      "dynamic_ceiling": "mezzo-piano",
      "emotional_register": ["knowing", "patient"],
      "carrier": "vinyl crackle throughout",
      "tempo_bpm": 62,
      "genres": ["dark jazz", "noir"],
      "exclusions": ["male vocals", "shouting", "belting"],
      "laws": ["No chorus.", "Never louder than mezzo-piano."],
      "filter_words": [],
      "modes": {
        "default": {"label": "Mara Contralto", "use": "Most tracks",
                    "emotional_register": ["knowing"],
                    "suno_language": "Female low contralto, smoky..."},
        "murmur": {"label": "The Murmur", "use": "Asides",
                   "emotional_register": ["private"],
                   "suno_language": "Female low contralto murmured..."}
      }
    }

A mode may also be a plain string, which is taken as its
suno_language. If no modes are given, one default mode is
built from the traits.
"""


import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

VOICE_NEGATIVE_RE = re.compile(
    r"\b(no|not|without|avoid|never|don't|dont|zero|minus|less)\b", re.I)
VOICE_CEILINGS = ("mezzo-piano", "mezzo-forte", "pianissimo",
                  "piano", "forte", "fortissimo")
VOICE_REGISTERS = (
    "bass-baritone", "low contralto", "contralto", "baritone",
    "soprano", "mezzo-soprano", "alto", "tenor", "bass",
)
VOICE_MAX_MODES = 8


def _voice_clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())


def _voice_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    return [str(v).strip() for v in value if str(v).strip()]


def _voice_infer_gender(text: str) -> str:
    low = (text or "").lower()
    if "female" in low or "contralto" in low or "soprano" in low \
            or re.search(r"\balto\b", low):
        return "female"
    if "male" in low or "baritone" in low or "tenor" in low \
            or re.search(r"\bbass\b", low):
        return "male"
    return ""


def _voice_infer_register(text: str) -> str:
    low = (text or "").lower()
    for register in VOICE_REGISTERS:
        if register in low:
            return register
    return ""


def _voice_infer_delivery(text: str) -> str:
    low = (text or "").lower()
    if "half-sung" in low or "half spoken half sung" in low:
        return "half-sung"
    if "whispered-sung" in low or "whispered sung" in low:
        return "whispered-sung"
    if "murmur" in low:
        return "murmured"
    if "spoken" in low or "speaking" in low or "conversational" in low:
        return "spoken word"
    if "sung" in low or "singing" in low:
        return "sung"
    return ""


def _voice_clean_negatives(text: str) -> tuple[str, list[str], list[str]]:
    """Clean negatives out of a Style vocal phrase, inline.

    Returns (cleaned_text, moved_to_exclusions, notes).
    Negatives are removed *inside* a clause, not by dropping
    the whole clause: "weathered rough gravelly voice not
    velvet smooth" keeps its timbre and moves "velvet smooth"
    to Exclusions, instead of losing the timbre with it.
    See the module docstring for the by-kind handling: a
    dynamic ceiling is kept positively, a "not X" sound goes
    to Exclusions, "not sung" is dropped because delivery
    already says spoken, and a verb like "pushes" is dropped
    with a note, not turned into an exclusion.
    """
    parts = [p.strip() for p in re.split(r",\s*", text) if p.strip()]
    kept: list[str] = []
    moved: list[str] = []
    notes: list[str] = []
    # A negative phrase: "not velvet smooth", "not young",
    # "never pushes" -- up to 3 words, stopping before the
    # next negative, "and", or a sentence break.
    neg_pat = re.compile(
        r"\b(not|never|without)\s+"
        r"([a-z][a-z\-]*(?:\s+(?!not\b|never\b|without\b|and\b)"
        r"[a-z][a-z\-]*){0,2})", re.I)
    verb_words = ("push", "pushes", "rush", "rushes", "fade", "fades")
    for original_part in parts:
        part = original_part
        # Dynamic ceiling first: "never louder than X" -> "at X".
        ceiling_match = re.search(
            r"never louder than (mezzo-piano|mezzo-forte|pianissimo|"
            r"piano|forte|fortissimo)", part, re.I)
        if ceiling_match:
            ceiling = ceiling_match.group(1).lower()
            part = re.sub(
                r"never louder than (mezzo-piano|mezzo-forte|pianissimo|"
                r"piano|forte|fortissimo)", f"at {ceiling}", part,
                flags=re.I)
            notes.append(
                f"Negative clause 'never louder than {ceiling}' "
                f"rewritten positively as 'at {ceiling}' "
                "(dynamic ceiling kept, negative wording removed).")
        # Then every remaining "not X" / "never X" in the clause.
        while True:
            match = neg_pat.search(part)
            if not match:
                break
            phrase = match.group(2).strip().rstrip(".")
            if phrase.lower() == "sung":
                notes.append(
                    "Negative phrase 'not sung' dropped from Style: "
                    "delivery already says spoken, so it adds nothing.")
            elif phrase.lower() in verb_words:
                notes.append(
                    f"Negative phrase '{match.group(0)}' dropped "
                    "from Style (negatives belong in Exclude only); "
                    "it was not added to Exclude because it does "
                    "not name a sound to avoid.")
            else:
                exclusion = phrase
                if phrase.lower() in ("young", "smooth"):
                    exclusion = f"{phrase} voice"
                if exclusion.lower() not in [m.lower() for m in moved]:
                    moved.append(exclusion)
                notes.append(
                    f"Negative phrase '{match.group(0)}' moved "
                    f"from Style to Exclusions as '{exclusion}' "
                    "(negatives belong in Exclude only).")
            part = (part[:match.start()] + part[match.end():]).strip()
            part = re.sub(r"\s+", " ", part).strip(" ,")
            part = re.sub(r"\s+([.,])", r"\1", part)
        if part:
            kept.append(part)
    return ", ".join(kept), moved, notes


def _voice_bracket(gender: str, register: str, delivery: str,
                   emotional: str, name: str) -> str:
    """One canonical bracket string for a voice mode.

    Short, on its own line, with gender/register so the
    refinement checker does not flag a genderless designation,
    and with delivery so Suno hears how, not just who.
    Gender and register are one clause ("male bass-baritone"),
    not two, because the refinement checker counts clauses
    after the colon and warns above 3: gender, register,
    emotional, delivery as four separate clauses scored
    68/100 on the Angus test, while the three-clause form
    scores 100/100.
    """
    first = f"{gender} {register}".strip()
    bits: list[str] = []
    if first:
        bits.append(first)
    if emotional:
        bits.append(emotional)
    if delivery:
        bits.append(delivery)
    inner = ", ".join(bits) if bits else name
    return f"[Vocal: {inner}]"


@dataclass
class VoiceMode:
    mode_id: str
    label: str = ""
    use: str = ""
    emotional_register: list[str] = field(default_factory=list)
    suno_language: str = ""
    bracket: str = ""

    @classmethod
    def from_dict(cls, mode_id: str, data) -> "VoiceMode":
        if isinstance(data, str):
            return cls(mode_id=mode_id, suno_language=_voice_clean_text(data))
        if not isinstance(data, dict):
            return cls(mode_id=mode_id)
        return cls(
            mode_id=mode_id,
            label=str(data.get("label", "")).strip(),
            use=str(data.get("use", "")).strip(),
            emotional_register=_voice_list(data.get("emotional_register")),
            suno_language=_voice_clean_text(data.get("suno_language", "")),
            bracket=str(data.get("bracket", "")).strip(),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.mode_id,
            "label": self.label,
            "use": self.use,
            "emotional_register": self.emotional_register,
            "suno_language": self.suno_language,
            "bracket": self.bracket,
        }


@dataclass
class VoiceProfile:
    name: str
    display_name: str = ""
    description: str = ""
    register: str = ""
    gender: str = ""
    timbre: list[str] = field(default_factory=list)
    delivery: str = ""
    pace: str = ""
    mic: str = ""
    dynamic_ceiling: str = ""
    emotional_register: list[str] = field(default_factory=list)
    carrier_name: str = ""
    carrier_language: str = ""
    tempo_bpm: float | None = None
    genres: list[str] = field(default_factory=list)
    exclusions: list[str] = field(default_factory=list)
    laws: list[str] = field(default_factory=list)
    filter_words: list[str] = field(default_factory=list)
    modes: dict[str, VoiceMode] = field(default_factory=dict)
    style_vocal: str = ""
    notes: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "VoiceProfile":
        def _list(key: str) -> list[str]:
            return _voice_list(data.get(key, []))

        carrier = data.get("carrier", "")
        carrier_name = ""
        carrier_language = ""
        if isinstance(carrier, dict):
            carrier_name = str(carrier.get("name", carrier.get("type", ""))).strip()
            carrier_language = _voice_clean_text(
                carrier.get("suno_language", carrier.get("description", "")))
        elif isinstance(carrier, str) and carrier.strip():
            carrier_language = _voice_clean_text(carrier)
        modes_data = data.get("modes", {}) or {}
        modes: dict[str, VoiceMode] = {}
        if isinstance(modes_data, dict):
            for mode_id, mode_data in modes_data.items():
                modes[str(mode_id)] = VoiceMode.from_dict(str(mode_id), mode_data)
        tempo = data.get("tempo_bpm")
        profile = cls(
            name=str(data.get("name", data.get("artist_id", ""))).strip(),
            display_name=str(data.get("display_name", "")).strip(),
            description=_voice_clean_text(data.get("description", "")),
            register=str(data.get("register", "")).strip(),
            gender=str(data.get("gender", "")).strip().lower(),
            timbre=_list("timbre"),
            delivery=str(data.get("delivery", "")).strip(),
            pace=str(data.get("pace", "")).strip(),
            mic=str(data.get("mic", "")).strip(),
            dynamic_ceiling=str(data.get("dynamic_ceiling", "")).strip(),
            emotional_register=_list("emotional_register"),
            carrier_name=carrier_name,
            carrier_language=carrier_language,
            tempo_bpm=float(tempo) if tempo is not None else None,
            genres=_list("genres"),
            exclusions=_list("exclusions") or _list("exclude"),
            laws=[_voice_clean_text(v) for v in _list("laws")],
            filter_words=_list("filter_words"),
            modes=modes,
        )
        return _voice_finalize(profile)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "display_name": self.display_name or self.name,
            "description": self.description,
            "register": self.register,
            "gender": self.gender,
            "timbre": self.timbre,
            "delivery": self.delivery,
            "pace": self.pace,
            "mic": self.mic,
            "dynamic_ceiling": self.dynamic_ceiling,
            "carrier": {
                "name": self.carrier_name,
                "suno_language": self.carrier_language,
            },
            "tempo_bpm": self.tempo_bpm,
            "genres": self.genres,
            "exclusions": self.exclusions,
            "laws": self.laws,
            "filter_words": self.filter_words,
            "style_vocal": self.style_vocal,
            "modes": {k: v.to_dict() for k, v in self.modes.items()},
            "bracket_commands": {k: v.bracket for k, v in self.modes.items()},
            "notes": self.notes,
        }

    def engine_fragment(self) -> dict:
        """What the prompt engine needs from this voice, as a dict.

        Merge it into an engine spec: vocal, tempo_bpm, genres,
        exclude, plus carrier as a section foley suggestion and
        modes as per-section vocal / command strings. Genres
        are kept to the engine's first 2; the rest are reported
        in notes by the engine if it trims them.
        """
        return {
            "vocal": self.style_vocal,
            "tempo_bpm": self.tempo_bpm,
            "genres": self.genres[:2],
            "exclude": self.exclusions,
            "carrier": self.carrier_language,
            "carrier_name": self.carrier_name,
            "modes": {k: v.bracket for k, v in self.modes.items()},
            "laws": self.laws,
        }

    def text(self) -> str:
        parts: list[str] = []
        parts.append(f"Voice: {self.display_name or self.name}")
        if self.description:
            parts.append(f"Description: {self.description}")
        parts.append(f"Style vocal: {self.style_vocal or '(none)'}")
        if self.tempo_bpm is not None:
            parts.append(f"Tempo: {self.tempo_bpm:g} BPM")
        if self.genres:
            parts.append(f"Genres: {', '.join(self.genres)}")
        if self.carrier_language:
            parts.append(f"Carrier: {self.carrier_language}")
        parts.append("")
        parts.append("Bracket commands (one per mode, reuse exactly):")
        if self.modes:
            for mode in self.modes.values():
                label = f" ({mode.label})" if mode.label else ""
                use = f" -- {mode.use}" if mode.use else ""
                parts.append(f"  {mode.mode_id}{label}: {mode.bracket}{use}")
        else:
            parts.append("  (none)")
        parts.append("")
        parts.append(f"Exclude: {', '.join(self.exclusions) if self.exclusions else '(none)'}")
        if self.laws:
            parts.append("")
            parts.append("Laws (checklist, not prompt text):")
            for law in self.laws:
                parts.append(f"  - {law}")
        if self.notes:
            parts.append("")
            parts.append("Notes (what was cleaned, warned, or moved):")
            for note in self.notes:
                parts.append(f"  - {note}")
        parts.append("")
        parts.append("Engine fragment (merge into an engine spec):")
        fragment = self.engine_fragment()
        for key, value in fragment.items():
            parts.append(f"  {key}: {value}")
        return "\n".join(parts)


def _voice_finalize(profile: VoiceProfile) -> VoiceProfile:
    """Fill style_vocal, brackets, exclusions, and notes."""
    notes: list[str] = list(profile.notes)
    # Default mode first, for style_vocal.
    default_mode = None
    for candidate in ("default", "angus_grumble", "contralto_default",
                      "broadcast_default"):
        if candidate in profile.modes:
            default_mode = profile.modes[candidate]
            break
    if default_mode is None and profile.modes:
        default_mode = next(iter(profile.modes.values()))
    # Register / gender / delivery: explicit fields win, otherwise
    # infer them from the default mode's suno_language.
    if not profile.register and default_mode is not None:
        profile.register = _voice_infer_register(default_mode.suno_language)
    if not profile.gender and default_mode is not None:
        profile.gender = _voice_infer_gender(default_mode.suno_language)
    if not profile.delivery and default_mode is not None:
        profile.delivery = _voice_infer_delivery(default_mode.suno_language)
    # Style vocal: default mode's suno_language, cleaned, wins;
    # otherwise build it from traits, in Fenrir vocal order.
    if default_mode is not None and default_mode.suno_language:
        cleaned, moved, clean_notes = _voice_clean_negatives(
            default_mode.suno_language)
        profile.style_vocal = cleaned
        notes.extend(clean_notes)
        for item in moved:
            if item.lower() not in [e.lower() for e in profile.exclusions]:
                profile.exclusions.append(item)
    else:
        bits: list[str] = []
        if profile.gender:
            bits.append(profile.gender)
        if profile.register:
            bits.append(profile.register)
        if profile.delivery:
            bits.append(profile.delivery)
        if profile.timbre:
            bits.append(", ".join(profile.timbre))
        if profile.pace:
            bits.append(profile.pace)
        if profile.mic:
            bits.append(profile.mic)
        if profile.dynamic_ceiling:
            bits.append(f"at {profile.dynamic_ceiling}")
        profile.style_vocal = ", ".join(b for b in bits if b)
    # Style is joined with ", " by the engine, so a trailing
    # period on the vocal phrase would become "grumbling.,"
    # in Style. Strip it here; internal sentence periods stay.
    profile.style_vocal = profile.style_vocal.strip().rstrip(".")
    # Dynamic ceiling from a cleaned "never louder than X" clause,
    # or from a range already in the Style phrase.
    if not profile.dynamic_ceiling:
        match = re.search(r"at (mezzo-piano|mezzo-forte|pianissimo|forte)",
                          profile.style_vocal, re.I)
        if match:
            profile.dynamic_ceiling = match.group(1).lower()
        elif "pianissimo to mezzo-piano" in profile.style_vocal.lower():
            profile.dynamic_ceiling = "pianissimo to mezzo-piano"
        elif "mezzo-piano" in profile.style_vocal.lower():
            profile.dynamic_ceiling = "mezzo-piano"
    # Modes: if none were given, build one default mode from traits.
    if not profile.modes:
        emotional = profile.emotional_register[0] if profile.emotional_register else ""
        profile.modes["default"] = VoiceMode(
            mode_id="default",
            label=f"{profile.display_name or profile.name} (default)",
            emotional_register=list(profile.emotional_register),
            suno_language=profile.style_vocal,
        )
    if len(profile.modes) > VOICE_MAX_MODES:
        notes.append(
            f"Modes capped at {VOICE_MAX_MODES} for readability; "
            "extra modes were kept in the profile but the first "
            f"{VOICE_MAX_MODES} are the ones printed first.")
    # Brackets: explicit bracket wins, otherwise build one.
    for mode in profile.modes.values():
        if mode.bracket:
            if not (mode.bracket.startswith("[") and mode.bracket.endswith("]")):
                mode.bracket = f"[{mode.bracket}]"
            continue
        emotional = mode.emotional_register[0] if mode.emotional_register else ""
        delivery = _voice_infer_delivery(mode.suno_language) or profile.delivery
        mode.bracket = _voice_bracket(
            profile.gender, profile.register, delivery, emotional,
            profile.display_name or profile.name)
    # Warnings that are not silent changes.
    if profile.register.strip().lower() == "baritone":
        notes.append(
            "Register 'baritone' alone tends to render high on "
            "Suno; consider 'bass-baritone' or 'low baritone' "
            "instead. The register was not changed for you.")
    if not profile.carrier_language:
        notes.append(
            "No carrier was given. For spoken or whispered "
            "tracks, a carrier (room tone, hum, ambience) that "
            "never leaves is what stops the track collapsing "
            "into a dry vacuum.")
    for word in profile.filter_words:
        haystacks = [profile.style_vocal] + [m.bracket for m in profile.modes.values()]
        if any(word.lower() in h.lower() for h in haystacks if h):
            notes.append(
                f"Filter-sensitive word '{word}' appears in the "
                "vocal phrase or a bracket. Describing the sound "
                "(e.g. rolled R's, weighted consonants) usually "
                "works better than naming the accent or label.")
    profile.notes = notes
    return profile


def voice_build(spec: dict) -> VoiceProfile:
    """Build a voice from a creator spec dict."""
    if not isinstance(spec, dict):
        raise ValueError("voice spec must be a dict")
    return VoiceProfile.from_dict(spec)


def voice_from_profile_json(data: dict) -> VoiceProfile:
    """Convert an Angus / Umbra / Deacon style profile JSON.

    Reads voice_modes, standard_exclusions, tempo_range,
    default_genres, signatures / ambient carrier, and
    architectural laws. The source file is never modified;
    conversion only rearranges what is already in it, with
    negative handling applied to its suno_language strings.
    """
    if not isinstance(data, dict):
        raise ValueError("profile JSON must be a dict")
    voice_modes = data.get("voice_modes", {}) or {}
    modes: dict[str, VoiceMode] = {}
    for mode_id, mode_data in voice_modes.items():
        modes[str(mode_id)] = VoiceMode.from_dict(str(mode_id), mode_data)
    # Carrier: furnace hum, booth, or ambient carrier, in that
    # order -- the first signature that is a room, not an
    # instrument, wins. Angus keeps his carrier outside
    # signatures, in standard_ambient_carrier.
    carrier_name = ""
    carrier_language = ""
    signatures = data.get("signatures", {}) or {}
    for key in ("furnace_hum", "ribbon_booth", "basement_room"):
        if key in signatures and isinstance(signatures[key], dict):
            carrier_name = str(signatures[key].get("id", key))
            carrier_language = _voice_clean_text(
                signatures[key].get("suno_language", ""))
            break
    ambient = data.get("standard_ambient_carrier", {}) or {}
    if not carrier_language and isinstance(ambient, dict):
        carrier_name = str(ambient.get("type", ""))
        components = ambient.get("components", []) or []
        carrier_language = ", ".join(str(c) for c in components)
        if carrier_language:
            carrier_language = f"{carrier_name} throughout: {carrier_language}" \
                if carrier_name else carrier_language
    tempo_range = data.get("tempo_range", {}) or {}
    tempo = None
    if isinstance(tempo_range, dict):
        tempo = tempo_range.get("preferred_bpm") or tempo_range.get("min_bpm")
    laws_data = data.get("architectural_laws", {}) or {}
    laws: list[str] = []
    if isinstance(laws_data, dict):
        for key, value in laws_data.items():
            laws.append(f"{key}: {value}")
    elif isinstance(laws_data, list):
        laws = [_voice_clean_text(v) for v in laws_data]
    profile = VoiceProfile(
        name=str(data.get("artist_id", "")).strip(),
        display_name=str(data.get("display_name", "")).strip(),
        description=_voice_clean_text(data.get("description", "")),
        carrier_name=carrier_name,
        carrier_language=carrier_language,
        tempo_bpm=float(tempo) if tempo is not None else None,
        genres=_voice_list(data.get("default_genres")),
        exclusions=_voice_list(data.get("standard_exclusions")),
        laws=laws,
        filter_words=_voice_list(data.get("filter_sensitive_words")),
        modes=modes,
    )
    return _voice_finalize(profile)


# ---------------------------------------------------------------------------
# Demo (an invented character, not Jay's profiles -- those are his
# to convert with ``voices convert``)
# ---------------------------------------------------------------------------

def _voice_demo_spec() -> dict:
    return {
        "name": "Mara",
        "display_name": "Mara",
        "description": "A night-shift singer in a room with one lamp on.",
        "register": "low contralto",
        "gender": "female",
        "timbre": ["smoky", "husky"],
        "delivery": "whispered-sung",
        "pace": "extremely slow",
        "mic": "extreme close-mic, very dry",
        "dynamic_ceiling": "mezzo-piano",
        "emotional_register": ["knowing", "patient"],
        "carrier": "vinyl crackle throughout",
        "tempo_bpm": 62,
        "genres": ["dark jazz", "noir"],
        "exclusions": ["male vocals", "shouting", "belting", "head voice"],
        "laws": ["Never louder than mezzo-piano.",
                 "Half of every track is the space between the words."],
        "modes": {
            "default": {
                "label": "Mara Contralto",
                "use": "Most tracks",
                "emotional_register": ["knowing"],
                "suno_language": "Female low contralto, smoky husky velvet timbre, whispered-sung, extremely slow phrasing with long pauses, extreme close-mic, very dry, at mezzo-piano",
            },
            "murmur": {
                "label": "The Murmur",
                "use": "Asides and single-word responses",
                "emotional_register": ["private"],
                "suno_language": "Female low contralto murmured just above a whisper, chest voice, extreme close-mic, very dry, barely voiced, trailing off",
            },
        },
    }


def voice_demo() -> int:
    profile = voice_build(_voice_demo_spec())
    print(profile.text())
    return 0


def voice_main(argv=None) -> int:
    """CLI: voices demo | voices build --spec-file spec.json [--output out.json] | voices convert --profile-file profile.json [--output out.json]"""
    if argv is None:
        argv = sys.argv[1:]
    if not argv or argv[0] == "demo":
        return voice_demo()
    if argv[0] == "build":
        parser = argparse.ArgumentParser(
            description="Build a character voice from a traits spec.")
        parser.add_argument("--spec-file", required=True)
        parser.add_argument("--output", default="")
        args = parser.parse_args(argv[1:])
        spec_data = json.loads(Path(args.spec_file).read_text(encoding="utf-8"))
        profile = voice_build(spec_data)
        print(profile.text())
        if args.output:
            Path(args.output).write_text(
                json.dumps(profile.to_dict(), indent=2), encoding="utf-8")
            print(f"\nWrote {args.output}")
        return 0
    if argv[0] == "convert":
        parser = argparse.ArgumentParser(
            description="Convert an artist profile JSON (Angus / Umbra / "
                        "Deacon format) into a voice.")
        parser.add_argument("--profile-file", required=True)
        parser.add_argument("--output", default="")
        args = parser.parse_args(argv[1:])
        data = json.loads(Path(args.profile_file).read_text(encoding="utf-8"))
        profile = voice_from_profile_json(data)
        print(profile.text())
        if args.output:
            Path(args.output).write_text(
                json.dumps(profile.to_dict(), indent=2), encoding="utf-8")
            print(f"\nWrote {args.output}")
        return 0
    print("Usage: voices {demo|build --spec-file spec.json "
          "[--output out.json]|convert --profile-file profile.json "
          "[--output out.json]}")
    return 2


# ======================================================================
# SECTION 6: songcraft -- songwriting craft checks and form planner
# ======================================================================

"""
Songcraft -- songwriting conventions, checked on a lyric sheet.

Fenrir checks Suno rule compliance, density checks singability at a
tempo, refinement checks formatting. None of them ask whether the
lyric is built like a song. This module does, using conventions
taught by songwriting teachers (Pat Pattison / Berklee and others;
see the project reference doc "songwriting-and-suno-v6-reference.md"):

* Title / hook placement: the title is usually the hook, and it
  usually sits in the first or last line of the chorus. If there is
  no chorus, it should land in the same spot of every verse.
* Verse matching: later verses reuse verse 1's melody, so they need
  the same number of lines, about the same syllables per line, and
  rhymes in the same positions.
* Verse advancement: verse 2 moves the story on; it does not restate
  verse 1.
* Form: a bridge usually appears once, after the second chorus; the
  chorus should not arrive too late; the voice should not wait too
  long (genre-dependent -- these are tips, not rules).
* Energy map: each section adds or removes at least one element,
  and a chorus should signal a lift (Suno picks the melody, so say
  it in the cue).
* Language: verses show (concrete, sensory), choruses sum up; chord
  names in lyrics get sung; a few rhyme pairs are worn-out cliches;
  an odd line count in a chorus feels unresolved.

What it cannot do: it reads text only. It does not hear melody,
check stress placement on beats, or judge whether a line is good.
Syllable counts are estimates. Every finding is a convention, and
a deliberate break (a mirrored bridge, a late chorus in a story
song) is fine -- the "Why" line says what the convention is for, so
you can decide.

Also here:
* convert_cues_to_brackets(): rewrite standalone direction cue
  lines from (parentheses) to [brackets], for listening tests of
  the community rule "instructions in parentheses can get sung".
* Form planner: standard song forms with each section's job, an
  energy map, and a skeleton engine spec to fill in.
"""

CRAFT_LEVEL_COST = {"ERROR": 25, "WARN": 8, "TIP": 2, "NOTE": 0}

_CRAFT_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "at", "for",
    "with", "by", "from", "up", "out", "as", "is", "it", "its", "it's", "be",
    "am", "are", "was", "were", "i", "im", "i'm", "me", "my", "you", "your",
    "we", "our", "us", "he", "she", "him", "her", "they", "them", "their",
    "this", "that", "these", "those", "so", "just", "then", "than", "do",
    "did", "does", "don't", "dont", "not", "no", "all", "if", "when", "what",
    "where", "how", "oh", "yeah", "ooh", "ah", "la", "na", "can", "will",
    "would", "could", "have", "has", "had", "been", "there", "here", "one",
}

_CRAFT_LIFT_WORDS = (
    "full", "fuller", "wide", "wider", "big", "bigger", "swell", "swells",
    "enter", "enters", "layered", "doubled", "harmon", "higher", "soar",
    "lift", "all instruments", "full band", "power", "louder", "anthem",
    "open up", "opens up", "kick in", "kicks in", "builds", "rises", "rising",
    "explod", "burst", "peak", "stack", "choir", "gang", "heavy", "heavier",
    "driving", "punch", "loud",
)
_CRAFT_STRIP_WORDS = (
    "alone", "sparse", "stripped", "drop out", "drops out", "quiet", "bare",
    "a cappella", "acapella", "solo", "half-time", "hushed", "whisper",
    "minimal", "breakdown", "slowing",
)
_CRAFT_ABSTRACT_WORDS = {
    "love", "loved", "pain", "heart", "hearts", "soul", "souls", "feel",
    "feeling", "feelings", "emotion", "emotions", "sad", "sadness", "happy",
    "happiness", "lonely", "loneliness", "hurt", "hurting", "broken",
    "forever", "sorrow", "despair", "destiny", "fate", "eternity", "dreams",
    "freedom", "truth", "hope", "fear",
}
_CRAFT_CLICHE_PAIRS = {
    frozenset(p) for p in (
        ("love", "above"), ("love", "dove"), ("fire", "desire"),
        ("heart", "apart"), ("heart", "start"), ("eyes", "skies"),
        ("eyes", "lies"), ("rain", "pain"), ("tears", "years"),
        ("soul", "whole"), ("night", "light"), ("baby", "maybe"),
        ("forever", "never"), ("true", "you"), ("cry", "goodbye"),
    )
}
_CRAFT_CHORD_RE = re.compile(
    r"\b[A-G](?:#|b)?(?:maj7|maj|min|m7|m|7|9|sus2|sus4|dim|aug|add9)\b"
    r"|\b[A-G][#b](?![a-z])")
_CRAFT_CUE_PREFIX_RE = re.compile(
    r"^(instrumental|instruments|vocal|vocals|foley|sound effect|nature sound|mood)\s*\d*\s*:\s*",
    re.I)


@dataclass
class CraftIssue:
    level: str      # ERROR | WARN | TIP | NOTE (information, no score cost)
    area: str       # Title | Verses | Form | Energy | Language | Cues
    section: str    # section header, or "" for the whole song
    message: str
    why: str
    fix: str

    def render(self) -> str:
        icon = {"ERROR": "✖", "WARN": "⚠", "TIP": "➜", "NOTE": "·"}.get(self.level, "·")
        where = f" [{self.section}]" if self.section else ""
        return (f"{icon} [{self.level} · {self.area}]{where} {self.message}\n"
                f"    Why: {self.why}\n"
                f"    Fix: {self.fix}")

    def to_dict(self) -> dict:
        return {"level": self.level, "area": self.area, "section": self.section,
                "message": self.message, "why": self.why, "fix": self.fix}


@dataclass
class CraftSection:
    header: str
    kind: str
    cues: list = field(default_factory=list)      # direction text, brackets/parens removed
    lines: list = field(default_factory=list)     # sung lead lines
    backing: list = field(default_factory=list)   # standalone (parenthetical) sung lines


@dataclass
class CraftReport:
    score: int
    issues: list
    sections: list
    title: str = ""
    hook_candidate: str = ""

    def counts(self) -> dict:
        out = {"ERROR": 0, "WARN": 0, "TIP": 0, "NOTE": 0}
        for issue in self.issues:
            out[issue.level] = out.get(issue.level, 0) + 1
        return out

    def text(self) -> str:
        lines = [f"Craft score: {self.score}/100 (songwriting conventions only -- "
                 "not a quality verdict, and deliberate breaks are fine)"]
        form = " -> ".join(s.header for s in self.sections) or "(no sections)"
        lines.append(f"Form: {form}")
        if self.hook_candidate:
            lines.append(f"Likely hook: {self.hook_candidate!r}")
        if not [i for i in self.issues if i.level != "NOTE"]:
            lines.append("No craft issues found.")
        for level, label in (("ERROR", "Must fix"), ("WARN", "Should look at"),
                             ("TIP", "Worth considering"), ("NOTE", "Notes")):
            group = [i for i in self.issues if i.level == level]
            if group:
                lines.append("")
                lines.append(f"{label}:")
                lines.extend(i.render() for i in group)
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {"score": self.score, "title": self.title,
                "hook_candidate": self.hook_candidate,
                "form": [s.header for s in self.sections],
                "issues": [i.to_dict() for i in self.issues]}


# ── Parsing ────────────────────────────────────────────────────────────

def _craft_kind(header: str) -> str:
    h = header.lower().strip()
    if re.search(r"pre[- ]?chorus|\bbuild\b|\blift\b|\bchannel\b|\bclimb\b", h):
        return "prechorus"
    if re.search(r"post[- ]?chorus", h):
        return "postchorus"
    if re.search(r"chorus|refrain|\bhook\b", h):
        return "chorus"
    if "verse" in h:
        return "verse"
    if "bridge" in h or "middle 8" in h or "middle eight" in h:
        return "bridge"
    if "intro" in h:
        return "intro"
    if re.search(r"outro|coda|\btag\b|ending", h):
        return "outro"
    if "spoken" in h:
        return "spoken"
    if re.search(r"instrumental|solo|interlude|breakdown|\bdrop\b|\bbreak\b", h):
        return "break"
    return "other"


def _craft_cue_text(raw: str) -> str:
    inner = raw.strip()[1:-1].strip()
    return _CRAFT_CUE_PREFIX_RE.sub("", inner)


def _craft_is_vocal_tag(raw: str) -> bool:
    inner = raw.strip()[1:-1].strip().lower()
    return inner.startswith(("vocal", "voice", "lead vocal", "backing vocal"))


def craft_parse(lyrics: str) -> list:
    """Split a lyric sheet into CraftSections.

    A bracket line starts a section unless it is a command tag
    ([Vocal: ...], [Instrumental: ...], [Cellos enter, ...]); a
    standalone (parenthetical) line before the first sung line of a
    section is a direction cue, after it a backing vocal. [End] stops.
    A [Duet: ...] / [Trio: ...] ensemble anchor above the first
    section is skipped, as are spec-sheet header blocks (version 6):
    the vocal-spec line, the [ANCHOR:] gear line, and the tagged
    spec-blocks line.
    """
    sections: list = []
    current = None
    for raw in lyrics.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.lower() == "[end]":
            break
        if current is None and ("][" in line
                                or line.lower().startswith("[anchor:")):
            # Spec-sheet header block above the first section
            # (version 6): the vocal-spec line and the tagged
            # spec-blocks line are concatenated/nested tags, and
            # the ANCHOR line is a single gear tag. None of them
            # is a section, and none of them is a sung line.
            continue
        is_bracket = line.startswith("[") and line.endswith("]") and "]" not in line[1:-1]
        is_paren = line.startswith("(") and line.endswith(")")
        if is_bracket:
            inner = line[1:-1].strip()
            if current is None and inner.lower().startswith(("duet", "trio", "quartet")):
                continue
            if current is not None and (_is_command_tag(inner)
                                        or (_craft_kind(inner) == "other"
                                            and "," in inner)):
                # A conductor command that carries no enter/drop
                # verb, e.g. [Guitars accelerate, repeated attacks]
                # or [Guitars feedback, decay], is still a cue for
                # the section it sits in, not a new section. Real
                # headers with a kind (verse, chorus, break, ...)
                # and comma-free custom headers (e.g. [Final
                # Consumption]) still start sections.
                if not _craft_is_vocal_tag(line):
                    current.cues.append(_craft_cue_text(line))
                continue
            current = CraftSection(header=inner, kind=_craft_kind(inner))
            sections.append(current)
            continue
        if current is None:
            current = CraftSection(header="(no header)", kind="other")
            sections.append(current)
        if is_paren:
            inner = line[1:-1].strip()
            if not current.lines or _CRAFT_CUE_PREFIX_RE.match(inner):
                current.cues.append(_CRAFT_CUE_PREFIX_RE.sub("", inner))
            else:
                current.backing.append(line)
            continue
        current.lines.append(line)
    return sections


def _craft_norm(text: str) -> str:
    text = text.lower().replace("’", "'").replace("‘", "'")
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"[^a-z0-9' ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _craft_words(text: str) -> list:
    return [w.strip("'") for w in _craft_norm(text).split() if w.strip("'")]


def _craft_content_words(text: str) -> set:
    return {w for w in _craft_words(text) if w not in _CRAFT_STOPWORDS and len(w) > 2}


def _craft_syllables(line: str) -> int:
    return count_syllables(line)


def _craft_last_word(line: str) -> str:
    words = _craft_words(line)
    return words[-1] if words else ""


def _craft_rhyme_key(word: str) -> str:
    """Rough rhyme key from spelling: last vowel nucleus + coda.

    Spelling is a poor guide to sound, so this only catches the
    common cases (sound/found, close/knows, more/outdoors). It is
    used for TIP-level comparisons only.
    """
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return ""
    if (len(w) > 3 and w.endswith("es") and w[-3] not in "aeiouy"
            and not w.endswith(("ses", "xes", "zes", "ches", "shes"))):
        w = w[:-2] + "s"
    elif (len(w) > 2 and w.endswith("e") and w[-2] not in "aeiouy"
          and not w.endswith("le") and re.search(r"[aeiouy]", w[:-1])):
        w = w[:-1]
    m = re.search(r"([aeiouy]+)([^aeiouy]*)$", w)
    if not m:
        return w
    nucleus, coda = m.groups()
    coda = coda.replace("gh", "").replace("w", "").replace("z", "s")
    coda = re.sub(r"(.)\1", r"\1", coda)
    if len(coda) > 1 and coda.endswith("s"):
        coda = coda[:-1]
    return nucleus[0] + coda


def _craft_rhyme_scheme(lines: list) -> str:
    keys, letters, out = {}, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", []
    for line in lines:
        key = _craft_rhyme_key(_craft_last_word(line))
        if key not in keys:
            keys[key] = letters[len(keys) % 26]
        out.append(keys[key])
    return "".join(out)


def _craft_title_in(line: str, title: str) -> bool:
    line_n, title_n = _craft_norm(line), _craft_norm(title)
    if not title_n:
        return False
    if f" {title_n} " in f" {line_n} ":
        return True
    content = [w for w in title_n.split() if w not in _CRAFT_STOPWORDS]
    words = set(line_n.split())
    return len(content) >= 2 and all(w in words for w in content)


# ── Checks ─────────────────────────────────────────────────────────────

def _craft_hook_candidate(sections: list) -> str:
    choruses = [s for s in sections if s.kind == "chorus" and s.lines]
    if choruses:
        counts: dict = {}
        for s in choruses:
            for line in s.lines:
                counts[_craft_norm(line)] = counts.get(_craft_norm(line), 0) + 1
        last = choruses[0].lines[-1]
        first = choruses[0].lines[0]
        # Prefer the last line of the first chorus (the payoff spot),
        # unless the first line is clearly repeated more.
        if counts.get(_craft_norm(first), 0) > counts.get(_craft_norm(last), 0):
            return first
        return last
    counts = {}
    for s in sections:
        for line in s.lines:
            key = _craft_norm(line)
            counts[key] = counts.get(key, 0) + 1
    repeated = [(n, k) for k, n in counts.items() if n >= 2]
    if repeated:
        n, key = max(repeated)
        for s in sections:
            for line in s.lines:
                if _craft_norm(line) == key:
                    return line
    return ""


def _craft_check_title(sections: list, title: str, add) -> None:
    sung = [s for s in sections if s.lines]
    if not sung:
        return
    choruses = [s for s in sections if s.kind == "chorus" and s.lines]
    verses = [s for s in sections if s.kind == "verse" and s.lines]
    hook = _craft_hook_candidate(sections)
    if not title:
        if hook:
            add("TIP", "Title", "", f"No title given. The likely hook is {hook!r}.",
                "The title is usually the hook -- the phrase listeners remember and search for.",
                f"Consider titling the song after the hook, e.g. {hook!r}.")
        return
    found_anywhere = any(_craft_title_in(l, title) for s in sung for l in s.lines)
    if choruses:
        placed, buried = [], []
        for s in choruses:
            hits = [i for i, l in enumerate(s.lines) if _craft_title_in(l, title)]
            if not hits:
                continue
            if 0 in hits or len(s.lines) - 1 in hits:
                placed.append(s.header)
            else:
                buried.append(s.header)
        if placed:
            return
        if buried:
            add("TIP", "Title", buried[0],
                f"The title {title!r} is in the chorus, but not in its first or last line.",
                "Listeners look for the title in the first or last line of the chorus; the last line works as the payoff.",
                "Move the title line to the end of the chorus (set it up with a rhyme in the line before), or open the chorus with it.")
            return
        if found_anywhere:
            add("WARN", "Title", "",
                f"The title {title!r} appears in the lyrics, but never in a chorus.",
                "The chorus is where the hook lives; a title sung only in a verse is easy to miss.",
                "Put the title in the first or last line of the chorus, or retitle the song after the chorus hook"
                + (f" ({hook!r})." if hook else "."))
            return
        add("WARN", "Title", "", f"The title {title!r} is never sung.",
            "The title is usually the hook. A title that never appears leaves listeners without a name for the song they remember.",
            ("Retitle the song after the hook, e.g. " + repr(hook) + ", or work the title into the first or last line of the chorus.")
            if hook else "Work the title into the first or last line of the chorus.")
        return
    # No chorus: a refrain should land in the same spot of every verse.
    if verses:
        spots = set()
        for s in verses:
            hits = [i for i, l in enumerate(s.lines) if _craft_title_in(l, title)]
            if not hits:
                spots.add(None)
            elif len(s.lines) - 1 in hits:
                spots.add("last")
            elif 0 in hits:
                spots.add("first")
            else:
                spots.add("middle")
        if spots in ({"last"}, {"first"}):
            return
        add("TIP", "Title", "",
            f"No chorus, and the title {title!r} does not land in the same spot of every verse.",
            "Without a chorus, a refrain line (usually the last line of each verse) carries the hook.",
            "End (or open) every verse with the title line, so it works as a refrain.")


def _craft_check_hook_repetition(sections: list, add) -> None:
    choruses = [s for s in sections if s.kind == "chorus" and s.lines]
    verses = [s for s in sections if s.kind == "verse" and s.lines]
    if len(choruses) == 1 and len(verses) >= 2:
        add("TIP", "Form", choruses[0].header,
            "The chorus is sung only once.",
            "Repetition is what makes a hook stick; most verse-chorus songs return to the chorus after each verse.",
            "Repeat the chorus after verse 2 (and again at the end), or treat the song as a story form without a chorus.")
    for s in sections:
        if s.kind == "chorus" and len(s.lines) >= 3 and len(s.lines) % 2 == 1:
            add("TIP", "Form", s.header,
                f"The chorus has {len(s.lines)} lines (an odd number).",
                "Odd line counts feel unresolved and lean forward; a chorus usually lands. Great for a pre-chorus or a question.",
                "If the chorus should feel settled, make it an even number of lines; if the lean is the point, keep it.")
            break


def _craft_check_verses(sections: list, add) -> None:
    verses = [s for s in sections if s.kind == "verse" and len(s.lines) >= 2]
    if len(verses) < 2:
        return
    first = verses[0]
    first_syl = [_craft_syllables(l) for l in first.lines]
    first_scheme = _craft_rhyme_scheme(first.lines)
    first_words = _craft_content_words(" ".join(first.lines))
    first_lines = {_craft_norm(l) for l in first.lines}
    for later in verses[1:]:
        syl = [_craft_syllables(l) for l in later.lines]
        pattern_a = "-".join(map(str, first_syl))
        pattern_b = "-".join(map(str, syl))
        if len(later.lines) != len(first.lines):
            add("WARN", "Verses", later.header,
                f"{later.header} has {len(later.lines)} lines; {first.header} has {len(first.lines)} "
                f"(syllables {pattern_b} vs {pattern_a}).",
                "Later verses usually reuse verse 1's melody. A different line count forces Suno to invent new phrasing.",
                f"Rewrite {later.header} to {len(first.lines)} lines, with about the same syllables per line as {first.header}.")
        else:
            off = [(i + 1, a, b) for i, (a, b) in enumerate(zip(first_syl, syl)) if abs(a - b) >= 3]
            if off:
                where = ", ".join(f"line {n}: {b} vs {a}" for n, a, b in off[:3])
                add("WARN", "Verses", later.header,
                    f"{later.header} doesn't match {first.header}'s rhythm ({where}; "
                    f"pattern {pattern_b} vs {pattern_a}).",
                    "Matching verses can share one melody. Vary line lengths within a verse, but repeat the same pattern in every verse.",
                    f"Bring each flagged line within about 2 syllables of the same line in {first.header}.")
            else:
                scheme = _craft_rhyme_scheme(later.lines)
                if scheme != first_scheme and len(set(first_scheme)) < len(first_scheme):
                    add("TIP", "Verses", later.header,
                        f"{later.header} rhymes {scheme}; {first.header} rhymes {first_scheme} "
                        "(rough spelling-based estimate).",
                        "Rhymes in the same positions let the melody resolve in the same places each verse.",
                        f"Move {later.header}'s rhymes to the positions {first.header} uses.")
        # Advancement: verse 2+ should not restate verse 1.
        repeats = [l for l in later.lines if _craft_norm(l) in first_lines]
        words = _craft_content_words(" ".join(later.lines))
        overlap = len(words & first_words) / max(1, len(words | first_words))
        if repeats and len(repeats) >= len(later.lines) / 2:
            add("WARN", "Verses", later.header,
                f"{later.header} repeats {len(repeats)} of {first.header}'s lines.",
                "Verses tell the story; a repeated verse stalls it (unless it's a deliberate refrain).",
                f"Use {later.header} to move the story on: what happens next, or what happened before.")
        elif overlap > 0.5 and len(words) >= 4:
            add("TIP", "Verses", later.header,
                f"{later.header} reuses most of {first.header}'s key words ({int(overlap * 100)}% overlap).",
                "Verse 2 should advance the story or show the chorus in a new light, not restate verse 1.",
                "Add a new event, detail, or angle -- ask 'what happened next?' or 'what happened before?'.")


def _craft_estimate_seconds(section: CraftSection, bpm: float, beats_per_line: float) -> float:
    if section.lines:
        beats = len(section.lines) * beats_per_line
    else:
        beats = (4 if section.kind == "intro" else 8) * 4
    return beats * 60.0 / bpm


def _craft_check_form(sections: list, bpm, beats_per_line: float, add) -> None:
    bridges = [s for s in sections if s.kind == "bridge"]
    if len(bridges) > 1:
        add("TIP", "Form", bridges[1].header,
            f"There are {len(bridges)} bridge sections.",
            "A bridge is usually a one-time contrast, after the second chorus. Ignore this if the repeat is deliberate (e.g. a mirrored answer).",
            "Keep one bridge, or label the second one for what it does (e.g. a final verse).")
    first_chorus = next((i for i, s in enumerate(sections) if s.kind == "chorus"), None)
    if bridges and first_chorus is not None:
        first_bridge = sections.index(bridges[0])
        if first_bridge < first_chorus:
            add("TIP", "Form", bridges[0].header, "The bridge comes before the first chorus.",
                "A bridge contrasts with sections the listener already knows, so it usually follows the second chorus.",
                "Move the bridge after the second chorus, or relabel it (it may be a pre-chorus).")
    for i, s in enumerate(sections):
        if s.kind == "prechorus":
            nxt = sections[i + 1] if i + 1 < len(sections) else None
            if nxt is None or nxt.kind != "chorus":
                add("TIP", "Form", s.header, "A pre-chorus that doesn't lead into a chorus.",
                    "A pre-chorus is a ramp; its job is to launch the chorus.",
                    "Follow it with the chorus, or relabel it.")
    if first_chorus is not None:
        before = [s for s in sections[:first_chorus] if s.lines]
        if len(before) >= 3:
            msg = f"The first chorus arrives after {len(before)} sung sections."
            if bpm:
                secs = sum(_craft_estimate_seconds(s, bpm, beats_per_line) for s in sections[:first_chorus])
                msg += f" (about {int(secs // 60)}:{int(secs % 60):02d} in, at {bpm:g} BPM)"
            add("TIP", "Form", sections[first_chorus].header, msg,
                "Streaming-era hits reach the hook quickly. Story songs often wait longer -- genre matters.",
                "Consider a shorter path to the first chorus, or a chorus-first opening.")
    first_sung = next((i for i, s in enumerate(sections) if s.lines), None)
    if first_sung is not None and first_sung >= 2:
        msg = f"The voice enters after {first_sung} instrumental sections."
        if bpm:
            secs = sum(_craft_estimate_seconds(s, bpm, beats_per_line) for s in sections[:first_sung])
            msg += f" (about {int(secs)} seconds, at {bpm:g} BPM)"
        add("TIP", "Form", sections[first_sung].header, msg,
            "Top-10 hits went from about 20-second intros (1980s) to about 5 seconds (2015). Genre-dependent; ambient and post-rock wait on purpose.",
            "Shorten the instrumental opening if you want to grab attention fast.")


def _craft_check_energy(sections: list, add) -> None:
    cue_sets = []
    for s in sections:
        items = set()
        for cue in s.cues:
            for part in cue.split(","):
                part = part.strip().lower().rstrip(".")
                if part:
                    items.add(part)
        cue_sets.append(items)
    if not any(cue_sets):
        if len([s for s in sections if s.lines]) >= 3:
            add("TIP", "Energy", "", "No section cues anywhere.",
                "Arrangement carries contrast: each section should add or remove at least one element. Suno will guess otherwise.",
                "Give each section a short cue (e.g. verse: sparse; chorus: fuller, harmonies).")
        return
    for i in range(1, len(sections)):
        a, b = sections[i - 1], sections[i]
        if cue_sets[i] and cue_sets[i] == cue_sets[i - 1] and a.kind != b.kind:
            add("TIP", "Energy", b.header,
                f"{b.header} has the same cue as {a.header}.",
                "Every section should add or remove at least one element, so the change is audible.",
                f"Add or drop one element in {b.header}'s cue.")
    for i, s in enumerate(sections):
        if s.kind != "chorus" or not cue_sets[i]:
            continue
        blob = " ".join(cue_sets[i])
        if any(w in blob for w in _CRAFT_STRIP_WORDS):
            continue  # a deliberately stripped chorus
        if any(w in blob for w in _CRAFT_LIFT_WORDS):
            continue
        prev = next((j for j in range(i - 1, -1, -1) if sections[j].kind in ("verse", "prechorus")), None)
        if prev is not None and len(cue_sets[prev]) >= len(cue_sets[i]):
            add("TIP", "Energy", s.header,
                f"{s.header}'s cue doesn't signal a lift over {sections[prev].header}.",
                "Choruses usually go higher, wider, or fuller. Suno picks the melody, so the lift has to be asked for.",
                "Add a lift word to the chorus cue, e.g. 'fuller', 'harmonies', 'higher melody', 'drums enter'.")
            break


def _craft_check_language(sections: list, add) -> None:
    for s in sections:
        for line in s.lines:
            if _CRAFT_CHORD_RE.search(re.sub(r"\([^)]*\)", " ", line)):
                add("WARN", "Language", s.header,
                    f"Possible chord name in a sung line: {line!r}.",
                    "Chord names in lyrics get sung, and Suno doesn't reliably follow them.",
                    "Describe harmony in Style or a cue instead (e.g. 'minor key', 'bittersweet major-to-minor shift').")
                break
    seen_pairs = set()
    for s in sections:
        ends = [_craft_last_word(l) for l in s.lines]
        for i in range(len(ends)):
            for j in range(i + 1, min(i + 3, len(ends))):
                pair = frozenset((ends[i], ends[j]))
                if pair in _CRAFT_CLICHE_PAIRS and pair not in seen_pairs:
                    seen_pairs.add(pair)
                    a, b = sorted(pair)
                    add("TIP", "Language", s.header, f"Worn rhyme pair: {a}/{b}.",
                        "Some rhyme pairs are so common the listener hears the second word coming.",
                        "Try a family or slant rhyme (same vowel, related consonant) to say what you mean more freshly.")
    for s in sections:
        if s.kind != "verse" or len(s.lines) < 4:
            continue
        abstract = [l for l in s.lines if set(_craft_words(l)) & _CRAFT_ABSTRACT_WORDS]
        if len(abstract) / len(s.lines) > 0.5:
            add("TIP", "Language", s.header,
                f"{len(abstract)} of {len(s.lines)} lines lean on feeling words (love, pain, heart, soul...).",
                "Verses usually show -- an object, a place, an action, a sense detail -- and the chorus sums it up.",
                "Swap one telling line for something the listener can see, hear, touch, or smell.")


def _craft_check_tag_length(lyrics: str, add, limit: int = 160) -> None:
    flagged = 0
    current = ""
    for raw in lyrics.splitlines():
        line = raw.strip()
        if not (line.startswith("[") and line.endswith("]")):
            continue
        if "][" in line:
            # A spec-header line (version 6) concatenates many tags;
            # it is not one long tag, so its length is not flagged.
            continue
        inner = line[1:-1].strip()
        if not _is_command_tag(inner):
            current = inner
            continue
        if len(inner) > limit:
            flagged += 1
            if flagged <= 2:
                add("TIP", "Cues", current,
                    f"A {len(inner)}-character bracket tag: [{inner[:50]}...].",
                    "Community reports: long tags carry more instruction but are more likely to be ignored or sung. "
                    "Brackets are suggestions, not commands.",
                    "Keep one idea per tag, about 2-5 descriptors; split a long tag into two short ones.")


def craft_check(lyrics: str, title: str = "", bpm=None,
                beats_per_line: float = 4.0) -> CraftReport:
    """Check a lyric sheet against songwriting conventions."""
    sections = craft_parse(lyrics)
    issues: list = []

    def add(level, area, section, message, why, fix):
        issues.append(CraftIssue(level, area, section, message, why, fix))

    sung = [s for s in sections if s.lines]
    if not sung:
        add("NOTE", "Form", "", "No sung lines: lyric craft checks were skipped.",
            "Instrumental tracks are judged by arrangement, not lyric form.",
            "Use the energy-map tips below, or `craft plan` for a section map.")
        _craft_check_energy(sections, add)
    else:
        _craft_check_title(sections, title, add)
        _craft_check_hook_repetition(sections, add)
        _craft_check_verses(sections, add)
        _craft_check_form(sections, bpm, beats_per_line, add)
        _craft_check_energy(sections, add)
        _craft_check_language(sections, add)
    _craft_check_tag_length(lyrics, add)
    score = max(0, 100 - sum(CRAFT_LEVEL_COST.get(i.level, 0) for i in issues))
    return CraftReport(score=score, issues=issues, sections=sections,
                       title=title, hook_candidate=_craft_hook_candidate(sections))


# ── Cue style conversion ──────────────────────────────────────────────

_CRAFT_INSTRUMENT_HINT = re.compile(
    r"\b(guitar|bass|drum|drums|snare|kick|piano|keys|synth|strings|cello|violin|"
    r"organ|brass|horn|pad|pads|808|percussion|instrument|instruments|full stop|"
    r"track ends|song ends|fade)\b", re.I)


def convert_cues_to_brackets(lyrics: str) -> str:
    """Rewrite standalone direction cue lines from (...) to [...].

    Converted: a standalone parenthetical line that comes before the
    first sung line of its section, or that starts with a cue word
    (instrumental:, vocal:, foley:, mood:) anywhere. Prefixes become
    [Instrumental: ...], [Vocal: ...], [Sound effect: ...], [Mood: ...];
    an unprefixed direction becomes [Instrumental: ...] if it names an
    instrument or an ending, else [Mood: ...]. Left alone: backing
    vocals (standalone parentheticals after sung lines, no cue word),
    inline parentheticals inside sung lines, and "(no vocals)", which
    Fenrir's Vacuum Drop expects verbatim.
    """
    out, seen_sung = [], False
    for raw in lyrics.splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            if not _is_command_tag(line[1:-1]):
                seen_sung = False
            out.append(raw)
            continue
        if not line:
            out.append(raw)
            continue
        if line.startswith("(") and line.endswith(")") and line.count("(") == 1:
            inner = line[1:-1].strip()
            m = _CRAFT_CUE_PREFIX_RE.match(inner)
            if inner.lower() == "no vocals" or (seen_sung and not m):
                out.append(raw)
                continue
            if m:
                word = m.group(1).lower()
                rest = inner[m.end():]
                label = {"instrumental": "Instrumental", "instruments": "Instrumental",
                         "vocal": "Vocal", "vocals": "Vocal", "foley": "Sound effect",
                         "sound effect": "Sound effect", "nature sound": "Nature sound",
                         "mood": "Mood"}.get(word, word.capitalize())
                out.append(f"[{label}: {rest}]")
            else:
                label = "Instrumental" if _CRAFT_INSTRUMENT_HINT.search(inner) else "Mood"
                out.append(f"[{label}: {inner}]")
            continue
        seen_sung = True
        out.append(raw)
    return "\n".join(out)


# ── Form planner ──────────────────────────────────────────────────────

CRAFT_SECTION_JOBS = {
    "intro": "Set the sound fast. Short (hits average ~5 seconds); genre decides.",
    "verse": "Tell the story with concrete, sensory detail. Lower range, lower energy.",
    "prechorus": "Ramp toward the chorus: build tension, often new chords (IV or ii).",
    "chorus": "The payoff: sum up the idea, title in the first or last line, higher and fuller.",
    "postchorus": "Echo the hook: a chant, riff, or repeated word.",
    "bridge": "One-time contrast after chorus 2: new angle, new chords, then back to the chorus.",
    "outro": "Wind down and end on purpose: name how it ends.",
    "break": "Instrumental contrast: drop out or feature one instrument.",
    "spoken": "Spoken passage: keep it short and put a carrier underneath.",
}

# Energy 0-4 and a cue hint per role; hints are starting points to edit.
CRAFT_ROLE_ENERGY = {
    "intro": (1, ["sparse", "sets the sound"]),
    "verse": (1, ["sparse", "room for the words"]),
    "verse+": (2, ["one new element enters"]),
    "prechorus": (2, ["building", "rising"]),
    "chorus": (3, ["fuller", "harmonies", "higher melody"]),
    "chorus+": (4, ["full band", "biggest moment", "harmonies"]),
    "postchorus": (3, ["hook riff", "chant"]),
    "bridge": (2, ["contrast", "new chords", "drums drop out"]),
    "break": (2, ["instrumental", "featured instrument"]),
    "outro": (1, ["winds down", "full stop, the track ends"]),
    "spoken": (1, ["spoken", "carrier underneath"]),
}

CRAFT_FORMS = {
    "verse-chorus": (
        "Verse-chorus (ABAB)",
        ["Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Outro"]),
    "verse-chorus-bridge": (
        "Verse-chorus-bridge (ABABCB) -- the most common pop/rock shape",
        ["Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"]),
    "pre-chorus": (
        "With pre-chorus (ABCABC + bridge)",
        ["Intro", "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus",
         "Chorus", "Bridge", "Chorus", "Outro"]),
    "chorus-first": (
        "Chorus-first (hook up front)",
        ["Chorus", "Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"]),
    "aaba": (
        "AABA (32-bar) -- title in the first or last line of each A section",
        ["Intro", "Verse 1", "Verse 2", "Bridge", "Verse 3", "Outro"]),
    "story": (
        "Story / strophic -- verses carry the plot, a refrain line ends each verse",
        ["Intro", "Verse 1", "Verse 2", "Verse 3", "Verse 4", "Outro"]),
}


def craft_plan(form: str = "verse-chorus-bridge", title: str = "", bpm=None) -> dict:
    """A section map for a standard form: jobs, energy, cue hints.

    Returns {"form", "label", "sections": [{"header", "kind", "job",
    "energy", "cue"}], "spec"} where "spec" is a skeleton engine
    spec (empty lyric lines) ready for `engine build` once filled in.
    """
    if form not in CRAFT_FORMS:
        raise ValueError(f"Unknown form {form!r}; known: {', '.join(CRAFT_FORMS)}")
    label, headers = CRAFT_FORMS[form]
    seen: dict = {}
    total = {k: sum(1 for h in headers if _craft_kind(h) == k) for k in CRAFT_SECTION_JOBS}
    rows = []
    for header in headers:
        kind = _craft_kind(header)
        seen[kind] = seen.get(kind, 0) + 1
        role = kind
        if kind == "verse" and seen[kind] > 1 and form not in ("aaba", "story"):
            role = "verse+"
        if kind == "chorus" and seen[kind] == total.get("chorus", 0) and seen[kind] > 1:
            role = "chorus+"
        energy, cue = CRAFT_ROLE_ENERGY.get(role, (2, []))
        if form in ("aaba", "story") and kind == "verse":
            energy, cue = (1 + min(seen[kind] - 1, 2), ["builds a little each verse"])
        job = CRAFT_SECTION_JOBS.get(kind, "")
        if form in ("aaba", "story") and kind == "verse":
            job = "Advance the story; end (or open) with the title line as a refrain."
        rows.append({"header": header, "kind": kind, "job": job,
                     "energy": energy, "cue": list(cue)})
    spec = {
        "title": title, "genres": [], "tempo_bpm": bpm, "moods": [], "vocal": "",
        "instruments": [], "production": [], "exclude": [], "delivery": "sung",
        "settings": {"variety": 0},
        "sections": [{"header": r["header"], "cue": r["cue"], "lines": []} for r in rows],
    }
    return {"form": form, "label": label, "sections": rows, "spec": spec}


def craft_plan_text(plan: dict) -> str:
    lines = [f"Form: {plan['label']}", ""]
    width = max(len(r["header"]) for r in plan["sections"])
    for r in plan["sections"]:
        bar = "■" * (r["energy"] + 1) + "□" * (4 - r["energy"])
        lines.append(f"{r['header']:<{width}}  {bar}  {r['job']}")
        if r["cue"]:
            lines.append(f"{'':<{width}}         cue hint: {', '.join(r['cue'])}")
    lines += ["",
              "Checklist:",
              "  1. One-sentence idea. Is it stable (resolved) or unstable (longing)?",
              "  2. Title in the first or last line of the chorus; set it up with a rhyme.",
              "  3. Verse 1 shows (senses); verse 2 moves the story; verses match line for line.",
              "  4. Each section adds or removes one element; the last chorus is the peak.",
              "  5. Suno: Variety 0, negatives only in Exclude, short cues, one change per test."]
    return "\n".join(lines)


# ── Demo fixtures: our own song, before and after the craft pass ──────

_CRAFT_DEMO_BEFORE = """[Intro]
(instrumental: fingerpicked acoustic guitar, faint machine hum, sparse)

[Verse 1]
(instrumental: fingerpicked acoustic guitar, upright bass, sparse)
[Vocal: female mezzo-soprano, wry, sung]
Line three ran hot again today
Don't trust the gauge
Go by the sound
I hid the good gloves on the shelf
The coffee's where it's always found

[Verse 2]
(instrumental: acoustic guitar, upright bass, brushed snare enters)
[Vocal: male bass-baritone, shy, half-sung]
Thanks for the gloves
They fit just right
I fixed the latch you couldn't close
You cross your sevens like my father
Funny what a pencil knows

[Chorus]
(instrumental: pedal steel swells, brushed snare, warm)
Tape it to the locker door
Write me longer than before
One of us is always leaving
When the other one walks in

[End]"""

_CRAFT_DEMO_AFTER = """[Intro]
(instrumental: fingerpicked acoustic guitar, faint machine hum, sparse)

[Verse 1]
(instrumental: fingerpicked acoustic guitar, upright bass, sparse)
[Vocal: female mezzo-soprano, wry, sung]
Line three ran hot again today
Don't trust the gauge
Go by the sound
I hid the good gloves on the shelf
The coffee's where it's always found

[Verse 2]
(instrumental: acoustic guitar, upright bass, brushed snare enters)
[Vocal: male bass-baritone, shy, half-sung]
Thanks for the gloves, they fit just right
I fixed the latch
You couldn't close
You cross your sevens like my dad
It's funny what a pencil knows

[Chorus]
(instrumental: pedal steel swells, brushed snare, warm)
Tape it to the locker door
Write me longer than before
One of us is always leaving
When the other one walks in

[End]"""


def craft_demo() -> int:
    for name, lyrics, title in (
            ("Before the craft pass", _CRAFT_DEMO_BEFORE, "Notes for the Next Shift"),
            ("After the craft pass", _CRAFT_DEMO_AFTER, "When the Other One Walks In")):
        print(f"=== {name} (title: {title}) ===")
        print(craft_check(lyrics, title=title, bpm=76).text())
        print()
    print("=== Form planner: verse-chorus-bridge ===")
    print(craft_plan_text(craft_plan("verse-chorus-bridge")))
    return 0


def craft_main(argv=None) -> int:
    """CLI: craft {check|forms|plan|brackets|demo}"""
    if argv is None:
        argv = sys.argv[1:]
    if not argv or argv[0] == "demo":
        return craft_demo()
    cmd, rest = argv[0], argv[1:]
    if cmd == "forms":
        for key, (label, headers) in CRAFT_FORMS.items():
            print(f"{key:<20} {label}")
            print(f"{'':<20} {' -> '.join(headers)}")
        print("\nSection jobs:")
        for kind, job in CRAFT_SECTION_JOBS.items():
            print(f"  {kind:<11} {job}")
        return 0
    if cmd == "check":
        parser = argparse.ArgumentParser(
            description="Check lyrics against songwriting conventions "
                        "(title/hook, verse matching, form, energy, language).")
        parser.add_argument("--lyrics", default="")
        parser.add_argument("--lyrics-file", default="")
        parser.add_argument("--title", default="")
        parser.add_argument("--bpm", type=float, default=None)
        parser.add_argument("--beats-per-line", type=float, default=4.0)
        parser.add_argument("--json", action="store_true")
        args = parser.parse_args(rest)
        lyrics = Path(args.lyrics_file).read_text(encoding="utf-8") if args.lyrics_file else args.lyrics
        if not lyrics.strip():
            parser.error("craft check needs --lyrics or --lyrics-file")
        report = craft_check(lyrics, title=args.title, bpm=args.bpm,
                             beats_per_line=args.beats_per_line)
        print(json.dumps(report.to_dict(), indent=2) if args.json else report.text())
        return 0
    if cmd == "plan":
        parser = argparse.ArgumentParser(
            description="Print a section map for a standard form, and "
                        "optionally write a skeleton engine spec.")
        parser.add_argument("--form", default="verse-chorus-bridge", choices=list(CRAFT_FORMS))
        parser.add_argument("--title", default="")
        parser.add_argument("--bpm", type=float, default=None)
        parser.add_argument("--spec-out", default="",
                            help="Write a skeleton engine spec JSON (fill in lyrics, then `engine build`).")
        args = parser.parse_args(rest)
        plan = craft_plan(args.form, title=args.title, bpm=args.bpm)
        print(craft_plan_text(plan))
        if args.spec_out:
            Path(args.spec_out).write_text(json.dumps(plan["spec"], indent=2), encoding="utf-8")
            print(f"\nWrote {args.spec_out}")
        return 0
    if cmd == "brackets":
        parser = argparse.ArgumentParser(
            description="Rewrite standalone direction cues from (parentheses) to [brackets].")
        parser.add_argument("--lyrics-file", required=True)
        parser.add_argument("--output", default="")
        args = parser.parse_args(rest)
        converted = convert_cues_to_brackets(Path(args.lyrics_file).read_text(encoding="utf-8"))
        if args.output:
            Path(args.output).write_text(converted, encoding="utf-8")
            print(f"Wrote {args.output}")
        else:
            print(converted)
        return 0
    print("Usage: craft {demo | forms | check --lyrics-file f [--title T] [--bpm N] [--json] | "
          "plan --form F [--title T] [--bpm N] [--spec-out spec.json] | "
          "brackets --lyrics-file f [--output out.txt]}")
    return 2


# ╔══════════════════════════════════════════════════════════════════╗
# ║  UNIFIED CLI -- the only new code in this file (plus the header)  ║
# ╚══════════════════════════════════════════════════════════════════╝

def _full_check(argv):
    """Run Fenrir, density, refinement, and craft checks on the same prompt."""
    parser = argparse.ArgumentParser(
        description="Run Fenrir rule compliance, syllable-to-BPM "
                    "density, formatting refinements, and songwriting "
                    "craft checks on the same prompt, and print all four scores.")
    parser.add_argument("--style", default="")
    parser.add_argument("--exclude", default="")
    parser.add_argument("--lyrics", default="")
    parser.add_argument("--lyrics-file", default="")
    parser.add_argument("--bpm", type=float, default=None)
    parser.add_argument("--delivery", default="sung",
                        choices=["sung", "spoken", "whisper", "rap"])
    parser.add_argument("--beats-per-line", type=float, default=4.0)
    parser.add_argument("--instrumental", action="store_true")
    parser.add_argument("--spoken-word", action="store_true")
    parser.add_argument("--variety", default=None,
                        help="Variety setting, e.g. 0 or Off.")
    parser.add_argument("--title", default="",
                        help="Song title, for the craft title/hook check.")
    args = parser.parse_args(argv)
    lyrics = args.lyrics
    if args.lyrics_file:
        lyrics = Path(args.lyrics_file).read_text(encoding="utf-8")
    if not lyrics.strip():
        parser.error("full-check needs --lyrics or --lyrics-file")
    if args.bpm is None and not args.style:
        parser.error("full-check needs --bpm or --style (for BPM parsing)")
    settings = SunoSettings()
    fenrir_issues = review(args.style, args.exclude, lyrics, settings,
                           instrumental=args.instrumental,
                           spoken_word=args.spoken_word)
    print(f"Fenrir prompt integrity score: "
          f"{prompt_integrity_score(fenrir_issues)}/100 (rule compliance only)")
    print(coach_report(fenrir_issues))
    print()
    density_report = validate(lyrics, bpm=args.bpm, style=args.style or None,
                              beats_per_line=args.beats_per_line,
                              delivery=args.delivery)
    print(report_text(density_report))
    print()
    refined = check_refinements(lyrics, style=args.style)
    print(f"Refinement formatting score: {refined['score']}/100 "
          "(formatting compliance only)")
    if not refined["issues"]:
        print("No refinement issues found.")
    for issue in refined["issues"]:
        print(f"{issue['level']} · {issue['area']}: {issue['message']}")
        print(f"    Why: {issue['why']}")
        print(f"    Fix: {issue['fix']}")
    var = variety_issue(args.variety)
    if var is not None:
        print(f"{var['level']} · {var['area']}: {var['message']}")
    print()
    bpm = args.bpm
    if bpm is None and args.style:
        m = re.search(r"(\d{2,3})\s*BPM", args.style, re.I)
        bpm = float(m.group(1)) if m else None
    print(craft_check(lyrics, title=args.title, bpm=bpm,
                      beats_per_line=args.beats_per_line).text())
    return 0


def _craft_attach(result, spec) -> None:
    """Add the songcraft score and notes to an engine result's validation."""
    report = craft_check(result.lyrics, title=spec.title, bpm=spec.tempo_bpm)
    if result.validation is None:
        result.validation = {}
    result.validation["craft"] = f"{report.score}/100 (songwriting conventions only)"
    result.validation["craft_details"] = [i.to_dict() for i in report.issues]


def _engine_command(argv):
    """Engine in the complete file: build, then validate the result.

    The standalone engine module prints a built prompt without
    validation (it must stay importable on its own). Here, all
    the checkers are in the same file, so a build also runs
    Fenrir, density, and refinement checks on what was built,
    and prints them in the result text.
    """
    if not argv or argv[0] == "demo":
        for name, spec_data in (("Horror demo", _engine_horror_spec()),
                                ("Duet demo", _engine_duet_spec()),
                                ("Conductor demo", _engine_conductor_spec()),
                                ("Unified demo", _engine_unified_spec())):
            spec = PromptEngineSpec.from_dict(spec_data)
            result = build_prompt_engine(spec)
            engine_validate_prompt(result, spec, review,
                                   prompt_integrity_score, coach_report,
                                   validate, report_text,
                                   check_refinements, variety_issue)
            _craft_attach(result, spec)
            print(f"=== {name} ===")
            print(result.text())
            print()
        return 0
    if argv[0] != "build":
        print("Usage: engine {demo|build --spec-file spec.json "
              "[--output out.txt] [--md out.md]}")
        return 2
    parser = argparse.ArgumentParser(
        description="Build a Suno prompt from a JSON spec, then "
                    "validate it with Fenrir, density, and refinement checks.")
    parser.add_argument("--spec-file", required=True)
    parser.add_argument("--output", default="")
    parser.add_argument("--md", default="",
                        help="Also write a copy-paste Markdown file for download.")
    parser.add_argument("--cue-style", default="", choices=["", "paren", "bracket"],
                        help="Override the spec's cue_style: paren (default) or bracket.")
    args = parser.parse_args(argv[1:])
    spec_data = json.loads(Path(args.spec_file).read_text(encoding="utf-8"))
    if args.cue_style:
        spec_data["cue_style"] = args.cue_style
    spec = PromptEngineSpec.from_dict(spec_data)
    result = build_prompt_engine(spec)
    engine_validate_prompt(result, spec, review,
                           prompt_integrity_score, coach_report,
                           validate, report_text,
                           check_refinements, variety_issue)
    _craft_attach(result, spec)
    print(result.text())
    if args.output:
        Path(args.output).write_text(result.text(), encoding="utf-8")
        print(f"\nWrote {args.output}")
    if args.md:
        Path(args.md).write_text(result.markdown(), encoding="utf-8")
        print("\nHere ya go! 🤖 beep boop beep — all done!")
        print(f"Wrote {args.md} (save this one -- it is the copy-paste version)")
    return 0


# ======================================================================
# SECTION 7: rockstar -- genre templates, style builder, album/setlist
# ======================================================================
#
# Merged 2026-12-11 from the standalone suno_toolkit_rockstar.py
# (v1.0.0, built 2026-11-04), at Fenrir's go-ahead. The standalone
# file is kept in the repo for reference. Three names were renamed
# on the way in because the complete file already has them:
#   demo -> rockstar_demo, main -> rockstar_main,
#   __version__ -> ROCKSTAR_VERSION
# Everything else kept its name; there were no other collisions.
# The module docstring follows as comments, then the code verbatim.
#
# Suno Toolkit — Rockstar module (v6).
#
# A small, standard-library-only module built from the *good* parts of
# Jay's Drive Rockstar material, rebuilt for Suno v6 — not a port of the
# old code.
#
# Sources, and what was taken from each
# -------------------------------------
# 1. ``luma_rockstar_music_bible.md`` (Drive, Mar 2026, v1.0 dated 2024):
#    genre tempo ranges, song structure templates A/B/C, album
#    sequencing roles, live setlist energy arc, and the songwriting
#    checklist. These are creative structure ideas, not prompt text.
# 2. ``suno_music_engine(1).py`` (Drive, Mar 2026, 901 lines):
#    its distinct genre templates (descriptors, subgenres, typical BPM,
#    mood suggestions, instrumentation) and its Album / Setlist /
#    MusicLibrary data model (add, reorder, search, JSON export/import).
# 3. ``Kimi_Agent_Cymatic Suno Music Engine.zip``: nothing was taken
#    for this module. It is a browser visualizer plus a v5.5 prompt
#    generator for calm genres only; its frequency-tuning wording is
#    not carried over.
#
# Deliberately NOT carried over
# -----------------------------
# - The old Rockstar v1 code itself: it simulates a LumaCore, imports
#   ``rockstar_persona_layer`` (not found in Drive), and targets Suno v5.
# - The old ``SunoAPIClient``: it was explicitly simulated — a random
#   track ID, ``audio_url: None``, and a check that always returns
#   "completed" with a made-up URL. This module makes no API call and
#   never claims a track was generated.
# - The old lyric-template helper: it only wrote a prompt *about*
#   writing lyrics, and silently fell back to love keywords for any
#   theme it did not know. This module does not invent lyrics and
#   does not guess a theme's keywords.
# - Named-artist references from the bible's influence lists. They
#   are inspiration, not prompt text, and are not in any Style string
#   this module builds.
# - Frequency / chakra / healing claims from the cymatic zip.
#   A Style prompt cannot retune Suno to a frequency.
#
# A flaw in the source, fixed by omission
# ---------------------------------------
# In ``suno_music_engine(1).py`` several genre templates are
# copy-paste duplicates of the rock template (classical, R&B,
# country, reggae, punk, experimental all return rock's descriptors,
# subgenres, BPM and instrumentation). Those entries are NOT included
# here as if they were distinct. Only templates that were actually
# distinct in the source are kept, plus the bible's three Rockstar
# genre approaches, which are marked as such.
#
# What this module outputs
# ------------------------
# It does NOT output audio, and it does NOT output a finished Suno
# track on its own. It outputs:
#
# - a Style string in Fenrir order (genre / tempo, vocal, instruments,
#   arrangement, production, ending), kept under the usual soft limit
#   where possible, with its length reported;
# - an engine-compatible track spec dict (the same shape
#   ``suno_toolkit_engine.build_prompt_engine`` takes), so the
#   existing engine + Fenrir / density / refinement checks can
#   validate a track built from it;
# - album roles, setlist sections, and a songwriting checklist.
#
# Lyrics are the user's. ``build_track_spec`` takes sections the
# user supplies; if none are supplied it returns the structure
# template with empty sections and a note saying so, rather than
# inventing lyric lines.
#
# Usage
# -----
#     python3 suno_toolkit_complete.py rockstar demo
#     python3 suno_toolkit_complete.py rockstar genres
#     python3 suno_toolkit_complete.py rockstar spec --genre alternative --tempo 120

import json
import sys
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional

ROCKSTAR_VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# Genre templates — distinct ones only (see module docstring)
# ---------------------------------------------------------------------------
# Each entry: descriptors, subgenres, bpm_range (low, high),
# moods, instruments {lead, rhythm, bass, percussion}.
GENRE_TEMPLATES: Dict[str, Dict] = {
    "rock": {
        "descriptors": ["electric guitars", "driving drums", "powerful vocals", "raw energy"],
        "subgenres": ["classic rock", "hard rock", "progressive rock", "garage rock", "psychedelic rock"],
        "bpm_range": (120, 140),
        "moods": ["energetic", "rebellious", "intense"],
        "instruments": {"lead": ["electric guitar", "vocals"], "rhythm": ["rhythm guitar", "keyboard"],
                        "bass": ["bass guitar"], "percussion": ["drums", "crash cymbals"]},
    },
    "pop": {
        "descriptors": ["catchy melodies", "polished production", "memorable hooks", "radio-friendly"],
        "subgenres": ["synth-pop", "indie pop", "dream pop", "electropop", "power pop"],
        "bpm_range": (100, 130),
        "moods": ["uplifting", "romantic", "euphoric"],
        "instruments": {"lead": ["vocals", "synth lead"], "rhythm": ["synth pads", "guitar"],
                        "bass": ["synth bass", "bass guitar"], "percussion": ["electronic drums", "claps"]},
    },
    "electronic": {
        "descriptors": ["synthesizers", "electronic beats", "atmospheric layers", "danceable"],
        "subgenres": ["house", "techno", "trance", "dubstep", "ambient", "IDM"],
        "bpm_range": (120, 150),
        "moods": ["euphoric", "dreamy", "intense"],
        "instruments": {"lead": ["synth lead", "sampled vocals"], "rhythm": ["synth chords", "arpeggiators"],
                        "bass": ["sub bass"], "percussion": ["drum machine", "hi-hats"]},
    },
    "hip_hop": {
        "descriptors": ["beats", "rhythmic flow", "bass-heavy", "urban sound"],
        "subgenres": ["boom bap", "trap", "lo-fi", "conscious", "alternative"],
        "bpm_range": (80, 140),
        "moods": ["intense", "dark", "uplifting"],
        "instruments": {"lead": ["rap vocals", "sampled melody"], "rhythm": ["chopped samples", "piano loops"],
                        "bass": ["808 bass", "sub bass"], "percussion": ["trap drums", "hi-hats", "snare rolls"]},
    },
    "jazz": {
        "descriptors": ["improvisation", "swing feel", "complex harmonies", "sophisticated"],
        "subgenres": ["bebop", "fusion", "smooth jazz", "modal jazz", "free jazz"],
        "bpm_range": (80, 160),
        "moods": ["peaceful", "melancholic", "dreamy"],
        "instruments": {"lead": ["saxophone", "trumpet", "piano"], "rhythm": ["piano chords", "guitar comping"],
                        "bass": ["upright bass", "electric bass"], "percussion": ["jazz drums", "brushes", "ride cymbal"]},
    },
    "metal": {
        "descriptors": ["heavy distortion", "aggressive", "complex riffs", "powerful"],
        "subgenres": ["thrash metal", "death metal", "progressive metal", "doom metal", "metalcore"],
        "bpm_range": (140, 200),
        "moods": ["intense", "angry", "dark"],
        "instruments": {"lead": ["screaming vocals", "shredding guitar"], "rhythm": ["palm-muted guitars"],
                        "bass": ["distorted bass"], "percussion": ["double kick drums", "blast beats", "china cymbals"]},
    },
    "indie": {
        "descriptors": ["lo-fi aesthetic", "authentic", "experimental", "underground"],
        "subgenres": ["indie rock", "indie folk", "shoegaze", "post-punk", "dream pop"],
        "bpm_range": (90, 130),
        "moods": ["dreamy", "melancholic", "nostalgic"],
        "instruments": {"lead": ["reverb-drenched vocals", "jangly guitar"], "rhythm": ["clean guitar", "organ"],
                        "bass": ["melodic bass"], "percussion": ["live drums", "tambourine"]},
    },
    "folk": {
        "descriptors": ["acoustic instruments", "storytelling", "traditional", "earthy"],
        "subgenres": ["contemporary folk", "folk rock", "americana", "celtic", "world folk"],
        "bpm_range": (70, 120),
        "moods": ["peaceful", "nostalgic", "melancholic"],
        "instruments": {"lead": ["acoustic guitar", "vocals", "fiddle"], "rhythm": ["acoustic guitar strumming", "banjo"],
                        "bass": ["upright bass"], "percussion": ["cajon", "shaker", "hand drums"]},
    },
    "blues": {
        "descriptors": ["soulful", "12-bar progression", "guitar-driven", "emotional"],
        "subgenres": ["delta blues", "electric blues", "soul blues", "blues rock"],
        "bpm_range": (60, 100),
        "moods": ["melancholic", "nostalgic", "peaceful"],
        "instruments": {"lead": ["blues guitar", "harmonica", "vocals"], "rhythm": ["rhythm guitar", "piano"],
                        "bass": ["bass guitar"], "percussion": ["drums", "hi-hat"]},
    },
    "alternative": {
        "descriptors": ["experimental", "genre-bending", "unique sound", "artistic"],
        "subgenres": ["art rock", "post-rock", "math rock", "noise rock", "avant-garde"],
        "bpm_range": (80, 150),
        "moods": ["dreamy", "intense", "dark"],
        "instruments": {"lead": ["unconventional vocals", "processed guitar"], "rhythm": ["textural guitar", "synth textures"],
                        "bass": ["effect-heavy bass"], "percussion": ["unconventional drums", "electronic percussion"]},
    },
    # Bible Rockstar approaches (marked as such in the docstring above).
    "alternative_rock": {
        "source": "rockstar bible",
        "descriptors": ["guitar-driven", "emotionally resonant", "structurally innovative", "dynamic shifts", "anthemic choruses"],
        "subgenres": ["arena rock", "garage rock", "indie rock"],
        "bpm_range": (80, 140),
        "moods": ["intense", "uplifting", "melancholic"],
        "instruments": {"lead": ["electric guitar", "vocals"], "rhythm": ["rhythm guitar"],
                        "bass": ["bass guitar"], "percussion": ["drums"]},
    },
    "power_pop": {
        "source": "rockstar bible",
        "descriptors": ["catchy hooks", "energetic delivery", "melodic focus", "tight arrangements"],
        "subgenres": ["lead single", "festival anthem", "crossover"],
        "bpm_range": (120, 160),
        "moods": ["uplifting", "energetic", "euphoric"],
        "instruments": {"lead": ["vocals", "electric guitar"], "rhythm": ["rhythm guitar", "keyboard"],
                        "bass": ["bass guitar"], "percussion": ["drums", "claps"]},
    },
    "acoustic_folk_rock": {
        "source": "rockstar bible",
        "descriptors": ["stripped-down", "storytelling-focused", "intimate", "lyric-forward", "organic instrumentation"],
        "subgenres": ["ballad", "album closer", "live acoustic"],
        "bpm_range": (60, 100),
        "moods": ["peaceful", "melancholic", "nostalgic"],
        "instruments": {"lead": ["acoustic guitar", "vocals"], "rhythm": ["acoustic guitar strumming"],
                        "bass": ["upright bass"], "percussion": ["cajon", "shaker"]},
    },
}

TEMPO_BANDS = {
    "slow": (60, 80),
    "mid": (80, 120),
    "fast": (120, 140),
    "very_fast": (140, 999),
}


def genre_template(name: str) -> Dict:
    """Return a copy of a genre template, or raise ValueError."""
    key = name.strip().lower().replace(" ", "_").replace("-", "_")
    if key not in GENRE_TEMPLATES:
        raise ValueError(f"unknown genre {name!r}; known: {', '.join(sorted(GENRE_TEMPLATES))}")
    return json.loads(json.dumps(GENRE_TEMPLATES[key]))


def tempo_band(bpm: int) -> str:
    for band, (low, high) in TEMPO_BANDS.items():
        if low <= bpm < high:
            return band
    return "very_fast"


def check_tempo_in_range(genre: str, bpm: int) -> Optional[str]:
    """Return a note if bpm is outside the genre's typical range, else None."""
    low, high = genre_template(genre)["bpm_range"]
    if bpm < low:
        return f"note: {bpm} BPM is below the typical {genre} range ({low}-{high})"
    if bpm > high:
        return f"note: {bpm} BPM is above the typical {genre} range ({low}-{high})"
    return None


# ---------------------------------------------------------------------------
# Song structures — bible templates A/B/C, plus the engine's named forms
# ---------------------------------------------------------------------------
SONG_TEMPLATES: Dict[str, List[str]] = {
    # Bible Template A: Classic Verse-Chorus
    "A": ["Intro", "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus", "Chorus",
          "Bridge", "Guitar Solo", "Final Chorus", "Outro"],
    # Bible Template B: Dynamic Build
    "B": ["Intro", "Verse 1", "Verse 2", "Chorus 1", "Verse 3", "Chorus 2",
          "Bridge", "Final Chorus", "Outro"],
    # Bible Template C: Non-Traditional
    "C": ["Section A", "Section B", "Section C", "Return to A", "Section D",
          "Climax Section", "Resolution"],
    "verse_chorus": ["Verse", "Chorus", "Verse", "Chorus", "Bridge", "Chorus"],
    "ballad": ["Verse", "Verse", "Chorus", "Verse", "Chorus", "Bridge", "Chorus", "Outro"],
    "aaba": ["A", "A", "B", "A"],
}


def structure_sections(template: str) -> List[str]:
    key = template.strip()
    if key not in SONG_TEMPLATES:
        raise ValueError(f"unknown structure {template!r}; known: {', '.join(sorted(SONG_TEMPLATES))}")
    return list(SONG_TEMPLATES[key])


# ---------------------------------------------------------------------------
# Style builder — Fenrir order, v6, no artist names, no frequency claims
# ---------------------------------------------------------------------------
def build_style(genre: str, tempo_bpm: int, vocal: str = "", instruments: Optional[List[str]] = None,
                arrangement: str = "", production: Optional[List[str]] = None,
                ending: str = "", moods: Optional[List[str]] = None) -> Dict:
    """Build a Style string in Fenrir order and report its length.

    Returns {"style": str, "length": int, "notes": [str]}. The caller
    (or the existing engine) is responsible for validation; this
    function does not claim a Fenrir score.
    """
    tpl = genre_template(genre)
    notes = []
    tempo_note = check_tempo_in_range(genre, tempo_bpm)
    if tempo_note:
        notes.append(tempo_note)
    parts = [genre.replace("_", " "), f"{tempo_bpm} BPM"]
    if moods:
        parts.extend(moods[:2])
    if vocal:
        parts.append(vocal)
    # Instruments: caller-supplied first, else the genre template's
    # lead + bass + first percussion, kept short for the Style field.
    if instruments is None:
        inst = tpl["instruments"]
        # Vocal is already in the vocal field; do not repeat "vocals" as an instrument.
        instruments = [i for i in inst["lead"] if i != "vocals"] + inst["bass"] + inst["percussion"][:1]
    parts.extend(instruments)
    if arrangement:
        parts.append(arrangement)
    if production:
        parts.extend(production)
    if ending:
        parts.append(ending)
    style = ", ".join(p for p in parts if p)
    if len(style) > 850:
        notes.append(f"note: Style is {len(style)} characters, over the 850 soft limit")
    return {"style": style, "length": len(style), "notes": notes}


# ---------------------------------------------------------------------------
# Track spec builder — output fits suno_toolkit_engine.build_prompt_engine
# ---------------------------------------------------------------------------
def build_track_spec(title: str, genre: str, tempo_bpm: int, moods: Optional[List[str]] = None,
                     vocal: str = "", instruments: Optional[List[str]] = None,
                     production: Optional[List[str]] = None, arrangement: str = "",
                     ending: str = "abrupt ending", exclude: Optional[List[str]] = None,
                     structure: str = "A", sections: Optional[List[Dict]] = None,
                     delivery: str = "sung") -> Dict:
    """Build an engine-compatible spec dict.

    ``sections`` is a list of {"header": ..., "lines": [...]} dicts
    supplied by the user. If none are supplied, the structure
    template's sections are returned with empty lines and a note —
    the user still has to write the lyrics.
    """
    tpl = genre_template(genre)
    notes = []
    tempo_note = check_tempo_in_range(genre, tempo_bpm)
    if tempo_note:
        notes.append(tempo_note)
    if instruments is None:
        inst = tpl["instruments"]
        instruments = [i for i in inst["lead"] if i != "vocals"] + inst["bass"] + inst["percussion"][:1]
    if moods is None:
        moods = tpl["moods"][:2]
    if sections is None:
        sections = [{"header": h, "lines": []} for h in structure_sections(structure)]
        notes.append("note: sections are a structure template only — no lyric lines were supplied")
    spec = {
        "title": title,
        "genres": [genre.replace("_", " ")],
        "tempo_bpm": tempo_bpm,
        "moods": moods[:2],
        "vocal": vocal,
        "instruments": instruments,
        "production": production or [],
        "arrangement": arrangement,
        "ending": ending,
        "exclude": exclude if exclude is not None else ["autotune", "pop", "clean singing"] if delivery == "sung" else ["vocals", "singing"],
        "delivery": delivery,
        "settings": {"variety": 0, "style_influence": 75, "weirdness": 25, "max_mode": True},
        "sections": sections,
        "rockstar_notes": notes,
    }
    return spec


# ---------------------------------------------------------------------------
# Album sequencing (bible) and setlist energy arc (bible)
# ---------------------------------------------------------------------------
def album_roles(n_tracks: int) -> List[str]:
    """Role for each album position, from the bible's sequencing guide.

    Track 1 opener, track 3 single candidate, track 7 midpoint shift,
    track 10 peak, last track resolution. Other positions get a
    generic role rather than a forced label.
    """
    roles = []
    for i in range(1, n_tracks + 1):
        if i == 1:
            roles.append("opener: hook immediately, set tone")
        elif i == 3:
            roles.append("single candidate: accessible, memorable")
        elif i == 7:
            roles.append("midpoint shift: change of pace, breath")
        elif i == 10:
            roles.append("peak moment: epic, emotional high")
        elif i == n_tracks and n_tracks > 1:
            roles.append("closing: resolution, departure")
        elif i == 2:
            roles.append("confirm identity: similar energy, different angle")
        else:
            roles.append("album track: deepen the world")
    return roles


SETLIST_ARC = [
    ("Opening", "high energy, immediate impact — 2-3 songs to grab attention"),
    ("Early set", "establish identity — mix of hits and deep cuts"),
    ("Middle", "breath, variety — slower song, acoustic moment"),
    ("Build", "energy rising — fan favorites, crowd participation"),
    ("Climax", "peak energy — biggest hits, maximum intensity"),
    ("Encore", "resolution, gratitude — final statement"),
]


def setlist_sections() -> List[Dict]:
    return [{"section": name, "purpose": purpose} for name, purpose in SETLIST_ARC]


def songwriting_checklist() -> List[str]:
    """Bible lyric / melody checklist, as plain items."""
    return [
        "Theme is clear and consistent",
        "Imagery is vivid and original",
        "Chorus is memorable and repeatable",
        "Bridge offers new perspective",
        "Language feels authentic to voice",
        "Rhyme scheme serves meaning, not vice versa",
        "Every line earns its place",
        "Verse melody contrasts with chorus",
        "Pre-chorus creates tension",
        "Chorus is the peak (or one of them)",
        "Repetition is intentional, not lazy",
    ]


# ---------------------------------------------------------------------------
# Track / Album / Setlist / Library — cleaned data model from the old engine
# ---------------------------------------------------------------------------
@dataclass
class RockstarTrack:
    title: str
    genre: str
    mood: str = ""
    tempo_bpm: int = 120
    theme: str = ""
    tags: List[str] = field(default_factory=list)
    duration_sec: Optional[int] = None  # only if the user supplies it; never guessed


@dataclass
class RockstarAlbum:
    title: str
    artist: str = ""
    tracks: List[RockstarTrack] = field(default_factory=list)

    def add_track(self, track: RockstarTrack) -> None:
        self.tracks.append(track)

    def reorder(self, titles_in_order: List[str]) -> None:
        by_title = {t.title: t for t in self.tracks}
        self.tracks = [by_title[t] for t in titles_in_order if t in by_title]

    def roles(self) -> List[Dict]:
        return [{"track": t.title, "role": r} for t, r in zip(self.tracks, album_roles(len(self.tracks)))]

    def to_dict(self) -> Dict:
        return {"title": self.title, "artist": self.artist,
                "tracks": [asdict(t) for t in self.tracks]}


@dataclass
class RockstarSetlist:
    name: str
    venue: str = ""
    sections: Dict[str, List[str]] = field(default_factory=dict)  # section name -> track titles

    def add_track(self, section: str, title: str) -> None:
        self.sections.setdefault(section, []).append(title)

    def to_dict(self) -> Dict:
        return {"name": self.name, "venue": self.venue, "sections": self.sections}


class RockstarLibrary:
    """In-memory library with JSON export/import and search."""

    def __init__(self) -> None:
        self.tracks: Dict[str, RockstarTrack] = {}
        self.albums: Dict[str, RockstarAlbum] = {}
        self.setlists: Dict[str, RockstarSetlist] = {}

    def add_track(self, track: RockstarTrack) -> None:
        self.tracks[track.title] = track

    def add_album(self, album: RockstarAlbum) -> None:
        self.albums[album.title] = album

    def add_setlist(self, setlist: RockstarSetlist) -> None:
        self.setlists[setlist.name] = setlist

    def search_by_genre(self, genre: str) -> List[RockstarTrack]:
        return [t for t in self.tracks.values() if t.genre == genre]

    def search_by_tag(self, tag: str) -> List[RockstarTrack]:
        return [t for t in self.tracks.values() if tag in t.tags]

    def stats(self) -> Dict:
        return {"tracks": len(self.tracks), "albums": len(self.albums), "setlists": len(self.setlists)}

    def export_json(self) -> str:
        return json.dumps({"tracks": [asdict(t) for t in self.tracks.values()],
                           "albums": [a.to_dict() for a in self.albums.values()],
                           "setlists": [s.to_dict() for s in self.setlists.values()]}, indent=2)

    @classmethod
    def import_json(cls, text: str) -> "RockstarLibrary":
        data = json.loads(text)
        lib = cls()
        for t in data.get("tracks", []):
            lib.add_track(RockstarTrack(**t))
        for a in data.get("albums", []):
            album = RockstarAlbum(a["title"], a.get("artist", ""))
            album.tracks = [RockstarTrack(**t) for t in a.get("tracks", [])]
            lib.add_album(album)
        for s in data.get("setlists", []):
            lib.add_setlist(RockstarSetlist(s["name"], s.get("venue", ""), s.get("sections", {})))
        return lib


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
def rockstar_demo() -> int:
    print("Rockstar v6 module — demo")
    print("Genres (distinct templates only):", ", ".join(sorted(GENRE_TEMPLATES)))
    print()
    result = build_style("alternative_rock", 120, vocal="male passionate rock vocal",
                         instruments=["electric guitar", "bass guitar", "drums"],
                         arrangement="verse-chorus structure with a dynamic bridge",
                         production=["raw", "powerful"], ending="abrupt ending",
                         moods=["intense"])
    print("Sample Style:", result["style"])
    print("Style length:", result["length"], "notes:", result["notes"])
    print()
    print("Structure A:", ", ".join(structure_sections("A")))
    print()
    album = RockstarAlbum("Demo Album")
    for i in range(1, 12):
        album.add_track(RockstarTrack(f"Track {i}", "alternative_rock", tempo_bpm=120))
    print("Album roles (11 tracks):")
    for r in album.roles():
        print(" -", r["track"] + ":", r["role"])
    print()
    print("Setlist arc:")
    for s in setlist_sections():
        print(" -", s["section"] + ":", s["purpose"])
    print()
    print("Songwriting checklist:")
    for item in songwriting_checklist():
        print(" [ ]", item)
    print()
    spec = build_track_spec("Rise Up (demo structure)", "alternative_rock", 120,
                            vocal="male passionate rock vocal", structure="A")
    print("Sample engine spec (structure only, no lyrics supplied):")
    print(json.dumps(spec, indent=2))
    return 0


def rockstar_main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] == "demo":
        return rockstar_demo()
    if argv[0] == "genres":
        for name in sorted(GENRE_TEMPLATES):
            tpl = GENRE_TEMPLATES[name]
            print(f"{name}: {tpl['bpm_range'][0]}-{tpl['bpm_range'][1]} BPM, "
                  f"moods={', '.join(tpl['moods'])}, subgenres={', '.join(tpl['subgenres'])}")
        return 0
    if argv[0] == "spec":
        # Minimal CLI: spec --genre X --tempo N [--title T]
        opts = dict(zip(argv[1::2], argv[2::2])) if len(argv) > 1 else {}
        genre = opts.get("--genre", "alternative_rock")
        tempo = int(opts.get("--tempo", "120"))
        title = opts.get("--title", "Untitled Rockstar Track")
        print(json.dumps(build_track_spec(title, genre, tempo), indent=2))
        return 0
    print("usage: suno_toolkit_complete.py rockstar [demo|genres|spec --genre X --tempo N]")
    return 2


def selftest() -> int:
    """Run the toolkit's own checks. Prints each result; returns 0 if all pass."""
    import contextlib
    import io

    results = []

    def check(name, fn):
        try:
            ok = bool(fn())
            detail = "" if ok else "returned False"
        except Exception as exc:  # report, keep going
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append((ok, name, detail))

    def quiet(fn, *a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rv = fn(*a, **k)
        return rv, buf.getvalue()

    # Syllables: both counters, the -es / -ed fixes.
    words = {"gloves": 1, "laughed": 1, "fixed": 1, "wanted": 2, "places": 2,
             "stories": 2, "lines": 1, "hundred": 2, "needed": 2,
             "couldn't": 2, "didn't": 2, "don't": 1, "can't": 1}
    check("syllables: Fenrir counter handles -es/-ed",
          lambda: all(_syllables(w) == n for w, n in words.items()))
    check("syllables: density counter handles -es/-ed",
          lambda: all(count_syllables_in_word(w) == n for w, n in words.items()))

    sheet = "[Verse 1]\n[Vocal: female alto]\nfirst line here\nsecond line here\n\n[Chorus]\n[Instrumental: piano, fuller]\nhook line\n\n[End]"
    check("Fenrir parser: [Vocal:]/[Instrumental:] tags stay in their section",
          lambda: [x["header"] for x in _split_sections(sheet)][:2] == ["Verse 1", "Chorus"]
          and len(_split_sections(sheet)[0]["cues"]) == 1)
    check("density parser: command tags stay in their section",
          lambda: [x.header for x in parse_sections(sheet)] == ["Verse 1", "Chorus"])
    check("refinement: bracket cue right after a header is not a spacing issue",
          lambda: not [i for i in check_refinements(sheet)["issues"] if i["area"] == "Spacing"])

    # Compose path fixes.
    def _compose_style_clean():
        result = compose_and_validate(genre="alternative", moods="intense", theme="loss",
                                      title="Selftest", tempo_start=90)
        return "builds through" not in result["paste_ready"]["style"]
    check("compose: no section names leaked into Style", _compose_style_clean)

    def _intro_grammar():
        for _ in range(60):
            spoken = GlumaContributor.craft_spoken_intro("loss")
            if spoken is None:
                break
            if "asked for" in spoken.text or "about empty" in spoken.text:
                return False
        return True
    check("Luma intro templates: no article-dropping lines", _intro_grammar)

    # Craft checks.
    before = craft_check(_CRAFT_DEMO_BEFORE, title="Notes for the Next Shift", bpm=76)
    check("craft: flags a title that is never sung",
          lambda: any(i.area == "Title" and i.level == "WARN" for i in before.issues))
    check("craft: flags verses that don't match verse 1",
          lambda: any(i.area == "Verses" and i.level == "WARN" for i in before.issues))
    after = craft_check(_CRAFT_DEMO_AFTER, title="When the Other One Walks In", bpm=76)
    check("craft: revised demo has no WARN/ERROR",
          lambda: not [i for i in after.issues if i.level in ("WARN", "ERROR")])
    check("craft: hook candidate is the chorus payoff line",
          lambda: before.hook_candidate == "When the other one walks in")
    mid = "[Verse 1]\na\nb\n\n[Chorus]\nfirst line\nwe hold the line tonight\nlast line\nend line\n\n[End]"
    check("craft: title mid-chorus is a TIP",
          lambda: any(i.area == "Title" and i.level == "TIP"
                      for i in craft_check(mid, title="hold the line").issues))
    check("craft: chord names in a sung line are flagged",
          lambda: any(i.area == "Language" for i in
                      craft_check("[Verse 1]\nplay it in Am then F#m\nsecond\n\n[End]").issues))
    check("craft: worn rhyme pair is a TIP",
          lambda: any("Worn rhyme" in i.message for i in
                      craft_check("[Verse 1]\nyou set my soul on fire\nyou are my one desire\na\nb\n\n[End]").issues))
    story = ("[Verse 1]\nthe mill shut down in May\nwe drove out to the bay\n"
             "and I still hear the bell\n\n[Verse 2]\nthe kids grew up and left\n"
             "the house is mostly kept\nand I still hear the bell\n\n[End]")
    check("craft: no-chorus refrain at the end of each verse passes the title check",
          lambda: not [i for i in craft_check(story, title="I Still Hear the Bell").issues
                       if i.area == "Title"])
    check("duration: 3:45 renders Fenrir format",
          lambda: _engine_duration_phrase("3:45") == "duration three minutes 45 seconds")
    check("duration: seconds and dict forms agree",
          lambda: _engine_duration_phrase(225) == _engine_duration_phrase({"minutes": 3, "seconds": 45}))
    check("duration: whole minutes omit seconds, empty stays empty",
          lambda: _engine_duration_phrase("4:00") == "duration four minutes"
          and _engine_duration_phrase(None) == "")
    check("duration: leads the built Style",
          lambda: build_prompt_engine({"title": "T", "genres": ["rock"],
                                       "duration": "3:45", "sections": []}).style
          .startswith("duration three minutes 45 seconds"))
    check("craft: instrumental lyrics skip lyric checks at no score cost",
          lambda: (lambda r: "skipped" in r.issues[0].message and r.score == 100)(
              craft_check("[Intro]\n(instrumental: piano)\n\n[Outro]\n(instrumental: full stop)\n\n[End]")))
    check("craft: very long bracket tag is a TIP",
          lambda: any(i.area == "Cues" for i in craft_check(
              "[Verse 1]\n[Instrumental: " + "slow heavy guitar, " * 12 + "]\nsung line\nanother\n\n[End]").issues))
    two_bridges = "[Verse 1]\na\nb\n\n[Chorus]\nc\nd\n\n[Bridge]\ne\nf\n\n[Bridge]\ng\nh\n\n[End]"
    check("craft: two bridges is a TIP",
          lambda: any("bridge sections" in i.message for i in craft_check(two_bridges).issues))

    # Cue conversion.
    conv = convert_cues_to_brackets(
        "[Verse 1]\n(instrumental: piano, sparse)\nsung line\n(ooh ooh)\n\n"
        "[Breakdown]\n(no vocals)\n(instrumental: music stops completely)\n\n[End]")
    check("brackets: direction cue converted",
          lambda: "[Instrumental: piano, sparse]" in conv)
    check("brackets: backing vocal after a sung line kept in parentheses",
          lambda: "(ooh ooh)" in conv)
    check("brackets: (no vocals) left verbatim", lambda: "(no vocals)" in conv)

    # Engine, both cue styles.
    def _engine(spec_data):
        spec = PromptEngineSpec.from_dict(spec_data)
        result = build_prompt_engine(spec)
        engine_validate_prompt(result, spec, review, prompt_integrity_score,
                               coach_report, validate, report_text,
                               check_refinements, variety_issue)
        _craft_attach(result, spec)
        return result
    paren = _engine(_engine_horror_spec())
    check("engine paren style: unchanged (instrumental: ...) cues",
          lambda: "(instrumental:" in paren.lyrics)
    bracket_spec = dict(_engine_horror_spec(), cue_style="bracket")
    bracket = _engine(bracket_spec)
    check("engine bracket style: no parenthetical cue lines",
          lambda: "(instrumental:" not in bracket.lyrics and "[Instrumental:" in bracket.lyrics)
    check("engine bracket style: outro still has terminal language for Fenrir",
          lambda: not [x for x in bracket.validation["fenrir_issues"] if "terminal" in x])
    check("engine bracket style: density finds no errors",
          lambda: not [x for x in bracket.validation["density_issues"] if x.startswith("ERROR")])
    check("engine: craft score attached",
          lambda: "craft" in paren.validation and "craft_details" in paren.validation)
    conductor = dict(_engine_conductor_spec(), cue_style="bracket")
    check("engine bracket style: conductor mood becomes [Mood: ...]",
          lambda: "[Mood:" in _engine(conductor).lyrics)

    # Unified mode (version 6).
    check("unified: conductor Style ceiling is 750",
          lambda: ENGINE_CONDUCTOR_STYLE_SOFT_LIMIT == 750)
    unified = _engine(_engine_unified_spec())
    check("unified: demo builds a spec-sheet header above conductor staging",
          lambda: unified.lyrics.startswith("[Who:")
          and "[ANCHOR:" in unified.lyrics
          and "[Mood:" in unified.lyrics
          and unified.lyrics.index("[ANCHOR:") < unified.lyrics.index("[Intro]"))
    check("unified: Style under the 750 cap",
          lambda: 500 <= len(unified.style) <= 750)
    check("unified: Lyrics use most of the 5,000 cap with spare",
          lambda: 4000 < len(unified.lyrics) < 5000)
    check("unified: refinement exempts the header blocks",
          lambda: unified.validation["refinement"].startswith("100/100"))
    check("unified: craft form skips header blocks and commands",
          lambda: [s.header for s in craft_parse(unified.lyrics)] ==
                  ["Intro", "Verse 1", "Pre-Chorus", "Chorus", "Break",
                   "Final Chorus", "Outro"])
    check("unified: craft score is 100",
          lambda: unified.validation["craft"].startswith("100/100"))
    check("unified: Style and Lyrics name the same gear",
          lambda: "PRS Custom 24" in unified.style
          and "PRS Custom 24" in unified.lyrics
          and "EVH 5150III" in unified.style
          and "EVH 5150III" in unified.lyrics)

    # Trio / ensemble support (2026-11-24).
    def _trio_builds():
        spec_data = dict(_engine_unified_spec())
        spec_data["ensemble_header"] = "Trio: low male, female, high tenor"
        result = _engine(spec_data)
        return ("[Trio: low male, female, high tenor]" in result.lyrics
                and "[Duet: male and female]" not in result.lyrics)
    check("ensemble: Trio header replaces the auto Duet header", _trio_builds)

    def _conductor_trims_to_750():
        spec_data = dict(_engine_conductor_spec())
        spec_data["production"] = ["wordy production descriptor"] * 12
        return len(_engine(spec_data).style) <= 750
    check("conductor: Style trims to the 750 ceiling", _conductor_trims_to_750)

    # Planner.
    def _plans_build():
        for form in CRAFT_FORMS:
            plan = craft_plan(form, title="Plan Test", bpm=90)
            _engine(plan["spec"])
        return True
    check("craft plan: every form yields a spec the engine can build", _plans_build)

    # Rockstar (version 7): a spec built by the module validates.
    # Baseline from the standalone module's first test (2026-11-04):
    # the demo alternative-rock spec validated at Fenrir 90/100.
    def _rockstar_spec_validates():
        spec_data = build_track_spec("Rise Up (demo structure)", "alternative_rock", 120,
                                     vocal="male passionate rock vocal", structure="A")
        result = _engine(spec_data)
        fenrir = int(result.validation["fenrir"].split("/")[0])
        return fenrir >= 90 and result.text().startswith("Title: Rise Up")
    check("rockstar: demo spec builds and validates (Fenrir 90+)", _rockstar_spec_validates)
    check("rockstar: genre templates are distinct (13)",
          lambda: len(GENRE_TEMPLATES) == 13)
    check("rockstar: album roles name the opener, single, midpoint, peak, closer",
          lambda: (album_roles(11)[0].startswith("opener")
                   and album_roles(11)[2].startswith("single candidate")
                   and album_roles(11)[6].startswith("midpoint shift")
                   and album_roles(11)[9].startswith("peak moment")
                   and album_roles(11)[10].startswith("closing")))

    # Demos and CLIs run end to end.
    for name, fn, args in (("combined demo", combined_main, (["demo"],)), ("luma demo", demo, ()),
                           ("density demo", _demo, ()),
                           ("extras demo", extras_demo, ()), ("engine demo", _engine_command, (["demo"],)),
                           ("voices demo", voice_demo, ()), ("craft demo", craft_demo, ()),
                           ("craft forms", craft_main, (["forms"],)),
                           ("rockstar demo", rockstar_demo, ()),
                           ("rockstar genres", rockstar_main, (["genres"],))):
        # Passes if it runs to the end without raising.
        check(f"runs: {name}", lambda fn=fn, args=args: (quiet(fn, *args), True)[1])
    check("runs: full-check with craft",
          lambda: "Craft score" in quiet(_full_check, ["--lyrics", _CRAFT_DEMO_AFTER, "--bpm", "76",
                                                      "--title", "When the Other One Walks In"])[1])

    passed = sum(1 for ok, _, _ in results if ok)
    for ok, name, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  -- {detail}" if detail else ""))
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


def main(argv=None):
    """Dispatch to the combined, density, extras, engine, voices, full-check, craft, rockstar, or selftest CLI."""
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        print(__doc__.strip().split("Usage")[0].rstrip())
        print("Usage: python suno_toolkit_complete.py "
              "{compose|check|demo|density|extras|engine|voices|luma-demo|"
              "full-check|craft|rockstar|selftest} ...")
        print("Run a subcommand with --help for its own options, e.g.:")
        print("  python suno_toolkit_complete.py density --help")
        print("  python suno_toolkit_complete.py extras --help")
        return 0
    cmd = argv[0]
    if cmd in ("compose", "check", "demo"):
        return combined_main(argv)
    if cmd == "density":
        return density_main(argv[1:])
    if cmd == "extras":
        return extras_main(argv[1:])
    if cmd == "engine":
        return _engine_command(argv[1:])
    if cmd == "voices":
        return voice_main(argv[1:])
    if cmd == "luma-demo":
        demo()
        return 0
    if cmd == "full-check":
        return _full_check(argv[1:])
    if cmd == "craft":
        return craft_main(argv[1:])
    if cmd == "rockstar":
        return rockstar_main(argv[1:])
    if cmd == "selftest":
        return selftest()
    print(f"Unknown command: {cmd!r}")
    print("Known commands: compose, check, demo, density, extras, "
          "engine, voices, luma-demo, full-check, craft, rockstar, selftest")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
