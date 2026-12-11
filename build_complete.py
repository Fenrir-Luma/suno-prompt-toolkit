#!/usr/bin/env python3
"""Rebuild suno_toolkit.pyz from the canonical complete file (version 6+).

History, and why this builder no longer assembles from parts:
* Up to version 4 (2026-10-28 to 2026-10-30), the complete file was
  assembled by this script from five separate source files
  (combined, infinity, extras, engine, voices), with an audited set
  of identifier renames. That assembly script is preserved as
  ``build_complete_v4.py`` in this same directory, and the last
  version-4 complete file as ``suno_toolkit_complete_v4.py``.
* On 2026-11-20 Jay edited the complete file directly and uploaded
  version 5: a new Section 6 (songcraft), a cue-style option for
  engine and compose, bracket tags read as cues, syllable-count
  fixes, and a selftest. The separate source files were NOT updated
  to match, so re-running the old assembly would silently destroy
  the version 5 changes. Do not run build_complete_v4.py.
* Since version 5 (adopted 2026-11-21), the complete file itself is
  the editable source of truth. Version 6 (built 2026-11-21) adds
  the unified prompting style: engine specs take "unified": true
  with a vocal spec, a gear ANCHOR line, and tagged spec blocks,
  rendered as a header above conductor staging; the conductor
  Style target is now 500-750; the refinement checker exempts
  spec-header blocks; craft's form parser skips header blocks
  and conductor commands. The version-5 builder is preserved as
  ``build_complete_v5.py`` in this same directory, and the last
  version-5 complete file as ``suno_toolkit_complete_v5.py``.
  Version 7 (2026-12-11) wires the Rockstar module in as
  Section 7 of the complete file; its markers are checked below.
  This script's job is the other half:
  verify it, then package it as the compressed ``suno_toolkit.pyz``
  (a zipapp: ``__main__.py`` calling the complete module's ``main``,
  plus the complete file itself, both deflate-compressed).

If the separate sources are ever brought up to date with the
complete file again, the assembly approach can be revived -- but
until then, edit the complete file, and rebuild the package here.

Run:  python3 build_complete.py
Output: workspace/goals/suno-prompt-toolkit-testing/files/suno_toolkit.pyz
        (symlinked from workspace/your_files/suno_toolkit.pyz)
"""

import hashlib
import pathlib
import py_compile
import shutil
import subprocess
import sys
import tempfile
import zipapp

ROOT = pathlib.Path.home() / "workspace" / "goals" / "suno-prompt-toolkit-testing" / "files"
YOUR_FILES = pathlib.Path.home() / "workspace" / "your_files"
COMPLETE = ROOT / "suno_toolkit_complete.py"
PYZ = ROOT / "suno_toolkit.pyz"

# Markers that must be present in the canonical file before it is
# packaged. These are the version 6 additions (plus the version 5
# section markers they build on); if they are missing, this is not
# the v6 file and packaging must stop, not proceed.
REQUIRED_MARKERS = (
    "SECTION 6: songcraft",
    "SECTION 7: rockstar",
    "def rockstar_main",
    "def craft_main",
    "def selftest",
    "cue_style",
    "Version 5 changes (2026-11-20)",
    "Version 6 changes (2026-11-21)",
    "def _engine_unified_spec",
    "ENGINE_UNIFIED_LYRICS_SOFT_LIMIT",
    "_spec_header_lines",
)

MAIN_PY = """import sys
from suno_toolkit_complete import main
if __name__ == "__main__":
    raise SystemExit(main())
"""


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build() -> pathlib.Path:
    text = COMPLETE.read_text(encoding="utf-8")
    missing = [m for m in REQUIRED_MARKERS if m not in text]
    if missing:
        raise SystemExit(
            f"Refusing to package {COMPLETE}: missing v6 markers: {missing}. "
            "This is not the version 6 canonical file."
        )
    py_compile.compile(str(COMPLETE), doraise=True)

    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "src"
        src.mkdir()
        shutil.copy2(COMPLETE, src / "suno_toolkit_complete.py")
        (src / "__main__.py").write_text(MAIN_PY, encoding="utf-8")
        zipapp.create_archive(
            str(src), str(PYZ), interpreter="/usr/bin/env python3",
            compressed=True,
        )
    # Verify the packaged file itself, not just the source: run its
    # selftest in a clean directory.
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [sys.executable, str(PYZ), "selftest"],
            cwd=tmp, capture_output=True, text=True, timeout=120,
        )
        if result.returncode != 0 or "checks passed" not in result.stdout:
            raise SystemExit(
                f"Packaged .pyz failed selftest (exit {result.returncode}):\n"
                f"{result.stdout}\n{result.stderr}"
            )
        last = result.stdout.strip().splitlines()[-1]
    link = YOUR_FILES / "suno_toolkit.pyz"
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to("../goals/suno-prompt-toolkit-testing/files/suno_toolkit.pyz")
    print(f"Complete file: {COMPLETE} "
          f"({COMPLETE.stat().st_size} bytes, sha256 {sha256(COMPLETE)[:16]}...)")
    print(f"Wrote {PYZ} ({PYZ.stat().st_size} bytes)")
    print(f"Selftest on the packaged file: {last}")
    return PYZ


if __name__ == "__main__":
    build()
