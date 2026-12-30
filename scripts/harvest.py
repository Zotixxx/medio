#!/usr/bin/env python3
"""
medio harvest helper

Batch-download audio URLs into audios/<language>/ and append catalog entries.

Usage:
    python scripts/harvest.py urls.txt

urls.txt format (one per line):
    <url> <language> <title> [mood1,mood2] [source]

Example:
    https://youtube.com/watch?v=xxx hindi "Hero Entry" dramatic,entry "Movie XYZ"
"""

import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = REPO_ROOT / "catalog.json"
AUDIOS_DIR = REPO_ROOT / "audios"

SUPPORTED_LANGS = {
    "hindi", "tamil", "telugu", "bengali", "marathi",
    "gujarati", "kannada", "malayalam", "punjabi", "other"
}

VALID_MOODS = {
    "dramatic", "comic", "sarcastic", "emotional", "entry",
    "villain", "mass", "romantic", "news", "political", "devotional", "other"
}

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def load_catalog():
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {"version": "1.0.0", "voices": []}

def save_catalog(cat):
    CATALOG_PATH.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def download_url(url, dest):
    """Download a URL to dest. Requires network; falls back gracefully."""
    try:
        import urllib.request
        with urllib.request.urlopen(url, timeout=30) as r, open(dest, "wb") as f:
            f.write(r.read())
        return True
    except Exception as e:
        print(f"  [skip] download failed for {url}: {e}", file=sys.stderr)
        return False

def parse_line(line):
    # url language title [moods] [source]
    parts = line.split(None, 4)
    if len(parts) < 3:
        return None
    url, language, title = parts[0], parts[1], parts[2]
    moods = parts[3].split(",") if len(parts) > 3 and parts[3] else ["other"]
    source = parts[4] if len(parts) > 4 else ""
    return url, language, title, moods, source

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    urls_file = Path(sys.argv[1])
    if not urls_file.exists():
        print(f"File not found: {urls_file}", file=sys.stderr)
        sys.exit(1)

    catalog = load_catalog()
    existing_ids = {v["id"] for v in catalog.get("voices", [])}
    added = 0

    with urls_file.open(encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            parsed = parse_line(line)
            if not parsed:
                print(f"[line {lineno}] skipping malformed line: {line[:60]}", file=sys.stderr)
                continue

            url, language, title, moods, source = parsed

            if language not in SUPPORTED_LANGS:
                print(f"[line {lineno}] unknown language '{language}', skipping", file=sys.stderr)
                continue

            moods = [m for m in moods if m in VALID_MOODS] or ["other"]
            lang_dir = AUDIOS_DIR / language
            lang_dir.mkdir(parents=True, exist_ok=True)

            ext = os.path.splitext(urlparse(url).path)[1] or ".mp3"
            file_stem = slugify(title) or "voice"
            dest_name = f"{file_stem}{ext}"
            dest = lang_dir / dest_name

            # avoid collisions
            counter = 1
            while dest.exists():
                dest = lang_dir / f"{file_stem}-{counter}{ext}"
                counter += 1

            ok = download_url(url, dest)
            if not ok:
                continue

            voice_id = f"{language}-{slugify(title)}-{hashlib.md5(url.encode()).hexdigest()[:6]}"
            if voice_id in existing_ids:
                print(f"[line {lineno}] duplicate id {voice_id}, skipping", file=sys.stderr)
                continue

            entry = {
                "id": voice_id,
                "title": title,
                "language": language,
                "region": "",
                "mood": moods,
                "source": source,
                "source_url": url,
                "file": str(dest.relative_to(REPO_ROOT)).replace(os.sep, "/"),
                "download_url": "",  # fill in after you know your raw GitHub URL
                "duration_seconds": 0.0,
                "format": ext.lstrip("."),
                "sample_rate_hz": 44100,
                "tags": moods,
                "contributor": "",
                "license": "fair-use",
                "added_at": ""
            }
            catalog.setdefault("voices", []).append(entry)
            existing_ids.add(voice_id)
            added += 1
            print(f"[line {lineno}] saved {dest}")

    save_catalog(catalog)
    print(f"\nDone. Added {added} voice(s). Edit catalog.json to fill download_url, duration_seconds, and added_at.")

if __name__ == "__main__":
    main()
