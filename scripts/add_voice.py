#!/usr/bin/env python3
"""
medio add_voice — AI-agent-friendly CLI to add a new voice to the Medio catalog.

Usage:
    python scripts/add_voice.py \
        --audio audios/hindi/my-clip.mp3 \
        --id hindi-my-clip-001 \
        --title "My Clip" \
        --language hindi \
        --mood comic \
        --source "YouTube: TOP 10 Trending memes sounds" \
        --source_url "https://youtu.be/hFlw4XCWEuU" \
        --search_phrase "अम्मी बचा ले" --script devanagari --meaning "Ammi, save me" \
        --search_phrase "ammi bacha le" --script hinglish --meaning "Ammi, save me" \
        --tags hindi,meme,trending,funny \
        --license fair-use \
        --contributor @yourhandle

Requirements:
    - audio file must exist
    - at least one --search_phrase must be provided
    - all required catalog fields must be present
"""

import argparse
import json
import os
import re
import sys
from datetime import date, datetime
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


def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def load_catalog():
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {"version": "1.1.0", "voices": []}


def save_catalog(cat):
    CATALOG_PATH.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def get_audio_duration(audio_path):
    """Return duration in seconds using ffprobe, or None if ffprobe unavailable."""
    try:
        import subprocess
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


def validate_args(args):
    errors = []

    # Audio file must exist
    audio_path = Path(args.audio)
    if not audio_path.exists():
        errors.append(f"Audio file not found: {args.audio}")
    else:
        # Must be inside audios/ for consistency
        try:
            audio_path.relative_to(AUDIOS_DIR)
        except ValueError:
            errors.append(
                f"Audio file must be inside {AUDIOS_DIR}, got: {args.audio}"
            )

    # Required fields
    if not args.id:
        errors.append("--id is required")
    if not args.title:
        errors.append("--title is required")
    if not args.language:
        errors.append("--language is required")
    if args.language not in SUPPORTED_LANGUAGES:
        errors.append(f"Unsupported language '{args.language}'. Use one of: {', '.join(sorted(SUPPORTED_LANGUAGES))}")
    if not args.source_url:
        errors.append("--source_url is required")
    if not args.tags:
        errors.append("--tags is required (comma-separated)")
    if not args.license:
        errors.append("--license is required")
    if args.license not in SUPPORTED_LICENSES:
        errors.append(f"Unsupported license '{args.license}'. Use one of: {', '.join(sorted(SUPPORTED_LICENSES))}")
    if not args.contributor:
        errors.append("--contributor is required")

    # At least one search phrase
    if not args.search_phrases:
        errors.append(
            "At least one --search_phrase is required (with --script and optional --meaning)"
        )

    # Moods
    if args.moods:
        moods = [m.strip() for m in args.moods.split(",") if m.strip()]
        bad = [m for m in moods if m not in SUPPORTED_MOODS]
        if bad:
            errors.append(f"Unsupported moods: {bad}. Use one of: {', '.join(sorted(SUPPORTED_MOODS))}")

    # Search phrases validation
    phrases = []
    for i, sp in enumerate(args.search_phrases):
        parts = [p.strip() for p in sp.split("||")]
        if len(parts) < 2:
            errors.append(
                f"search_phrase #{i+1} must be 'text||script||meaning' (meaning optional), got: {sp}"
            )
            continue
        text, script = parts[0], parts[1]
        meaning = parts[2] if len(parts) > 2 else ""
        if script not in SUPPORTED_SCRIPTS:
            errors.append(
                f"search_phrase #{i+1}: unsupported script '{script}'. Use one of: {', '.join(sorted(SUPPORTED_SCRIPTS))}"
            )
        phrases.append({"text": text, "script": script, "meaning": meaning})

    return errors, phrases


def main():
    parser = argparse.ArgumentParser(description="Add a voice to the Medio catalog")
    parser.add_argument("--audio", required=True, help="Path to audio file inside audios/")
    parser.add_argument("--id", required=True, help="Unique voice id, e.g. hindi-my-clip-001")
    parser.add_argument("--title", required=True, help="Human-readable title")
    parser.add_argument("--language", required=True, help="Language code (hindi, tamil, ...)")
    parser.add_argument("--region", default="", help="Region, e.g. north-india, tamil-nadu")
    parser.add_argument(
        "--moods", default="other", help="Comma-separated moods (default: other)"
    )
    parser.add_argument("--source", default="", help="Source description")
    parser.add_argument("--source_url", required=True, help="Source URL")
    parser.add_argument(
        "--search_phrase", action="append", default=[],
        help="Searchable phrase as 'text||script||meaning' (repeatable)"
    )
    parser.add_argument(
        "--tags", required=True, help="Comma-separated tags"
    )
    parser.add_argument(
        "--license", required=True, help=f"License ({', '.join(sorted(SUPPORTED_LICENSES))})"
    )
    parser.add_argument("--contributor", required=True, help="Contributor handle, e.g. @user")
    parser.add_argument("--added_at", default=None, help="Date YYYY-MM-DD (default: today)")
    parser.add_argument("--duration_seconds", type=float, default=None, help="Duration in seconds (auto-detected if omitted)")
    parser.add_argument("--commercial_use", action="store_true", help="Commercial use is allowed")
    parser.add_argument("--no_commercial_use", action="store_true", help="Commercial use is NOT allowed (default)")
    parser.add_argument("--attribution_required", action="store_true", help="Attribution is required (default)")
    parser.add_argument("--no_attribution", action="store_true", help="Attribution is NOT required")
    parser.add_argument("--rights_notes", default="", help="Notes about rights and provenance")
    parser.add_argument("--source_timestamp", type=float, default=None, help="Source timestamp in seconds (optional)")

    args = parser.parse_args()

    errors, phrases = validate_args(args)
    if errors:
        print("Validation errors:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    catalog = load_catalog()
    voices = catalog.setdefault("voices", [])
    existing_ids = {v["id"] for v in voices}

    if args.id in existing_ids:
        print(f"Error: id '{args.id}' already exists in catalog", file=sys.stderr)
        sys.exit(1)

    # Duration: auto-detect if not provided
    duration = args.duration_seconds
    if duration is None:
        detected = get_audio_duration(Path(args.audio))
        if detected is not None:
            duration = detected
        else:
            print("Warning: could not auto-detect duration (ffprobe not found). Set --duration_seconds manually.", file=sys.stderr)
            duration = 0.0

    moods = [m.strip() for m in args.moods.split(",") if m.strip()] or ["other"]
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    added_at = args.added_at or date.today().isoformat()

    entry = {
        "id": args.id,
        "title": args.title,
        "language": args.language,
        "region": args.region,
        "mood": moods,
        "source": args.source,
        "source_url": args.source_url,
        "source_timestamp_seconds": args.source_timestamp,
        "file": str(Path(args.audio).relative_to(REPO_ROOT)).replace(os.sep, "/"),
        "download_url": "",  # contributor must fill after push, or we can template it
        "duration_seconds": duration,
        "format": Path(args.audio).suffix.lstrip("."),
        "sample_rate_hz": 44100,
        "tags": tags,
        "search_phrases": phrases,
        "contributor": args.contributor,
        "license": args.license,
        "commercial_use": args.commercial_use and not args.no_commercial_use,
        "attribution_required": args.attribution_required and not args.no_attribution,
        "rights_notes": args.rights_notes,
        "added_at": added_at,
    }

    voices.append(entry)
    save_catalog(catalog)

    print(f"✅ Added voice '{args.id}' to catalog.json")
    print(f"   Audio: {entry['file']}")
    print(f"   Duration: {duration}s")
    print(f"   Search phrases: {len(phrases)}")
    print()
    print("⚠️  Remember to set 'download_url' to your raw GitHub URL after pushing:")
    print(f"   https://raw.githubusercontent.com/Zotixxx/medio/main/{entry['file']}")


if __name__ == "__main__":
    main()
