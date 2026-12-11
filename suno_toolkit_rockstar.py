"""Suno Toolkit — Rockstar module (v6).

A small, standard-library-only module built from the *good* parts of
Jay's Drive Rockstar material, rebuilt for Suno v6 — not a port of the
old code.

Sources, and what was taken from each
-------------------------------------
1. ``luma_rockstar_music_bible.md`` (Drive, Mar 2026, v1.0 dated 2024):
   genre tempo ranges, song structure templates A/B/C, album
   sequencing roles, live setlist energy arc, and the songwriting
   checklist. These are creative structure ideas, not prompt text.
2. ``suno_music_engine(1).py`` (Drive, Mar 2026, 901 lines):
   its distinct genre templates (descriptors, subgenres, typical BPM,
   mood suggestions, instrumentation) and its Album / Setlist /
   MusicLibrary data model (add, reorder, search, JSON export/import).
3. ``Kimi_Agent_Cymatic Suno Music Engine.zip``: nothing was taken
   for this module. It is a browser visualizer plus a v5.5 prompt
   generator for calm genres only; its frequency-tuning wording is
   not carried over.

Deliberately NOT carried over
-----------------------------
- The old Rockstar v1 code itself: it simulates a LumaCore, imports
  ``rockstar_persona_layer`` (not found in Drive), and targets Suno v5.
- The old ``SunoAPIClient``: it was explicitly simulated — a random
  track ID, ``audio_url: None``, and a check that always returns
  "completed" with a made-up URL. This module makes no API call and
  never claims a track was generated.
- The old lyric-template helper: it only wrote a prompt *about*
  writing lyrics, and silently fell back to love keywords for any
  theme it did not know. This module does not invent lyrics and
  does not guess a theme's keywords.
- Named-artist references from the bible's influence lists. They
  are inspiration, not prompt text, and are not in any Style string
  this module builds.
- Frequency / chakra / healing claims from the cymatic zip.
  A Style prompt cannot retune Suno to a frequency.

A flaw in the source, fixed by omission
---------------------------------------
In ``suno_music_engine(1).py`` several genre templates are
copy-paste duplicates of the rock template (classical, R&B,
country, reggae, punk, experimental all return rock's descriptors,
subgenres, BPM and instrumentation). Those entries are NOT included
here as if they were distinct. Only templates that were actually
distinct in the source are kept, plus the bible's three Rockstar
genre approaches, which are marked as such.

What this module outputs
------------------------
It does NOT output audio, and it does NOT output a finished Suno
track on its own. It outputs:

- a Style string in Fenrir order (genre / tempo, vocal, instruments,
  arrangement, production, ending), kept under the usual soft limit
  where possible, with its length reported;
- an engine-compatible track spec dict (the same shape
  ``suno_toolkit_engine.build_prompt_engine`` takes), so the
  existing engine + Fenrir / density / refinement checks can
  validate a track built from it;
- album roles, setlist sections, and a songwriting checklist.

Lyrics are the user's. ``build_track_spec`` takes sections the
user supplies; if none are supplied it returns the structure
template with empty sections and a note saying so, rather than
inventing lyric lines.

Usage
-----
    python3 suno_toolkit_rockstar.py demo
    python3 suno_toolkit_rockstar.py genres
    python3 suno_toolkit_rockstar.py spec --genre alternative --tempo 120
"""

import json
import sys
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional

__version__ = "1.0.0"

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
def demo() -> int:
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


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] == "demo":
        return demo()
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
    print("usage: suno_toolkit_rockstar.py [demo|genres|spec --genre X --tempo N]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
