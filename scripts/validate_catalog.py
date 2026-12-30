#!/usr/bin/env python3
"""
medio validate_catalog — validate catalog.json before committing / merging.

Checks:
  - catalog.json is valid JSON
  - every voice has all required fields
  - search_phrases is present and non-empty (mandatory for discoverability)
  - language, moods, scripts are supported values
  - audio file exists in audios/
  - duration_seconds matches ffprobe (if ffprobe available)
  - no duplicate ids

Usage:
    python scripts/validate_catalog.py
"""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = REPO_ROOT / "catalog.json"
AUDIOS_DIR = REPO_ROOT / "audios"

SUPPORTED_LANGUAGES = {
    "hindi", "tamil", "telugu", "bengali", "marathi",
    "gujarati", "kannada", "malayalam", "punjabi", "other"
}

SUPPORTED_MOODS = {
    "dramatic", "comic", "sarcastic", "emotional", "entry",
    "villain", "mass", "romantic", "news", "political", "devotional", "other"
}

SUPPORTED_SCRIPTS = {
    "devanagari", "hinglish", "english", "tamil", "telugu",
    "bengali", "marathi", "gujarati", "kannada", "malayalam", "punjabi"
}

SUPPORTED_LICENSES = {"fair-use", "creative-commons", "public-domain", "other"}

REQUIRED_FIELDS = [
    "id", "title", "language", "file", "download_url",
    "duration_seconds", "tags", "search_phrases", "license", "added_at",
    "commercial_use", "attribution_required", "rights_notes",
]


def get_duration(audio_path):
    try:
        res = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(audio_path),
            ],
            capture_output=True, text=True, check=True,
        )
        return round(float(res.stdout.strip()), 3)
    except Exception:
        return None


def main():
    if not CATALOG_PATH.exists():
        print(f"❌ catalog.json not found at {CATALOG_PATH}", file=sys.stderr)
        sys.exit(1)

    try:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"❌ catalog.json is not valid JSON: {e}", file=sys.stderr)
        sys.exit(1)

    voices = catalog.get("voices", [])
    if not isinstance(voices, list):
        print("❌ 'voices' must be a list", file=sys.stderr)
        sys.exit(1)

    errors = []
    warnings = []
    seen_ids = set()

    for i, v in enumerate(voices):
        prefix = f"voice[{i}]"

        # Required fields
        for field in REQUIRED_FIELDS:
            if field not in v:
                errors.append(f"{prefix}: missing required field '{field}'")
            elif v[field] in (None, ""):
                errors.append(f"{prefix}: required field '{field}' is empty")

        # Duplicate id
        vid = v.get("id")
        if vid:
            if vid in seen_ids:
                errors.append(f"{prefix}: duplicate id '{vid}'")
            seen_ids.add(vid)

        # Language
        lang = v.get("language")
        if lang and lang not in SUPPORTED_LANGUAGES:
            errors.append(f"{prefix}: unsupported language '{lang}'")

        # Moods
        for m in v.get("mood", []):
            if m not in SUPPORTED_MOODS:
                errors.append(f"{prefix}: unsupported mood '{m}'")

        # License
        lic = v.get("license")
        if lic and lic not in SUPPORTED_LICENSES:
            errors.append(f"{prefix}: unsupported license '{lic}'")

        # search_phrases mandatory and non-empty
        phrases = v.get("search_phrases")
        if not isinstance(phrases, list) or len(phrases) == 0:
            errors.append(f"{prefix}: 'search_phrases' must be a non-empty list (at least one searchable phrase)")
        else:
            for j, p in enumerate(phrases):
                if not p.get("text"):
                    errors.append(f"{prefix}: search_phrases[{j}] missing 'text'")
                if p.get("script") and p["script"] not in SUPPORTED_SCRIPTS:
                    errors.append(f"{prefix}: search_phrases[{j}] unsupported script '{p['script']}'")

        # Audio file exists
        audio_file = v.get("file")
        if audio_file:
            audio_path = REPO_ROOT / audio_file
            if not audio_path.exists():
                errors.append(f"{prefix}: audio file not found: {audio_file}")
            else:
                # Duration check
                detected = get_duration(audio_path)
                if detected is not None:
                    listed = v.get("duration_seconds")
                    if listed is not None and abs(detected - listed) > 0.5:
                        warnings.append(
                            f"{prefix}: duration mismatch — listed {listed}s, actual {detected}s"
                        )
                # sample_rate sanity
                sr = v.get("sample_rate_hz")
                if sr and sr not in (8000, 11025, 16000, 22050, 32000, 44100, 48000):
                    warnings.append(f"{prefix}: unusual sample_rate_hz '{sr}'")

        # download_url should be a URL
        du = v.get("download_url", "")
        if du and not du.startswith(("http://", "https://")):
            warnings.append(f"{prefix}: download_url does not look like a URL: {du}")

        # Rights fields sanity
        cu = v.get("commercial_use")
        if cu is not None and not isinstance(cu, bool):
            errors.append(f"{prefix}: commercial_use must be boolean (true/false)")
        ar = v.get("attribution_required")
        if ar is not None and not isinstance(ar, bool):
            errors.append(f"{prefix}: attribution_required must be boolean (true/false)")
        rn = v.get("rights_notes", "")
        if rn == "":
            warnings.append(f"{prefix}: rights_notes is empty — add provenance/reuse guidance")

    # Summary
    if errors:
        print(f"❌ Validation failed — {len(errors)} error(s):", file=sys.stderr)
        for e in errors:
            print(f"   • {e}", file=sys.stderr)
        if warnings:
            print("\nWarnings:", file=sys.stderr)
            for w in warnings:
                print(f"   • {w}", file=sys.stderr)
        sys.exit(1)

    print(f"✅ catalog.json valid — {len(voices)} voice(s), all required fields present")
    print(f"   Every voice has at least one searchable phrase: ✅")

    if warnings:
        print(f"\n⚠️  {len(warnings)} warning(s):")
        for w in warnings:
            print(f"   • {w}")

    sys.exit(0)


if __name__ == "__main__":
    main()
