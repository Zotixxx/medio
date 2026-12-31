#!/usr/bin/env python3
"""
myinstants.com scraper for Medio — Indian meme voice library.

Scrapes the "Trending in India" section of myinstants.com and downloads
MP3 clips into a staging directory. Then you can review and add them to
the Medio catalog.

Usage:
    python scripts/scrape_myinstants.py --max-pages 50 --delay 1.0

Safety:
    - Respects a configurable delay between requests
    - Stages files in /tmp/medio_scrape/ (not directly in repo)
    - Skips duplicates and failed downloads
    - Generates a catalog.json fragment you can merge

Output:
    /tmp/medio_scrape/audios/         <- downloaded MP3s
    /tmp/medio_scrape/catalog_fragment.json  <- new catalog entries
    /tmp/medio_scrape/manifest.csv   <- source URL, slug, title, status
"""

import csv
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import urllib.request

BASE = "https://www.myinstants.com"
INDEX_URL = BASE + "/en/index/in/"

STAGE_DIR = Path("/tmp/medio_scrape")
AUDIO_DIR = STAGE_DIR / "audios"
MANIFEST_PATH = STAGE_DIR / "manifest.csv"
CATALOG_FRAGMENT_PATH = STAGE_DIR / "catalog_fragment.json"

MEDIO_REPO = Path("/mnt/d/vs_code/medio")
MEDIO_CATALOG = MEDIO_REPO / "catalog.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}


def fetch(url, timeout=30):
    """Fetch a URL and return text, or None on failure."""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  [ERR] fetch {url}: {e}", file=sys.stderr)
        return None


def download_mp3(url, dest):
    """Download an MP3 to dest. Returns True on success."""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
            f.write(r.read())
        return True
    except Exception as e:
        print(f"  [ERR] download {url}: {e}", file=sys.stderr)
        return False


def extract_clips_from_index(html):
    """
    Extract clip entries from an index page HTML.
    Returns list of dicts: {title, slug, page_url, mp3_url}
    """
    clips = []

    # Find instant links: /<lang>/instant/<slug>-<id>/ or /<lang>/instant/<slug>/
    instant_pattern = re.compile(
        r'href="(/[a-z]{2}/instant/[^"]+)"[^>]*>([^<]+)</a>'
    )
    for match in instant_pattern.finditer(html):
        page_path = match.group(1)
        title = match.group(2).strip()

        # Skip non-clip links (like "More", logos, etc.)
        if not page_path.startswith("/en/instant/"):
            continue

        # Extract slug from page path: /<lang>/instant/<slug>-<id>/ or /<lang>/instant/<slug>/
        m = re.match(r"/[a-z]{2}/instant/([^/]+?)/?$", page_path)
        if not m:
            continue
        slug_with_id = m.group(1)

        # Remove trailing numeric ID if present: slug-12345 -> slug
        slug = re.sub(r'-\d+$', '', slug_with_id)

        # Clean title
        title = re.sub(r'\s+', ' ', title).strip()
        if not title or len(title) < 2:
            continue

        mp3_url = f"{BASE}/media/sounds/{slug}.mp3"
        page_url = f"{BASE}{page_path}"

        clips.append({
            "title": title,
            "slug": slug,
            "page_url": page_url,
            "mp3_url": mp3_url,
        })

    # Deduplicate by slug
    seen = set()
    unique = []
    for c in clips:
        if c["slug"] not in seen:
            seen.add(c["slug"])
            unique.append(c)
    return unique


def load_existing_ids():
    """Load existing catalog IDs from the Medio repo to skip duplicates."""
    if MEDIO_CATALOG.exists():
        try:
            cat = json.loads(MEDIO_CATALOG.read_text(encoding="utf-8"))
            return {v["id"] for v in cat.get("voices", [])}
        except Exception:
            return set()
    return set()


def slugify_for_id(title):
    """Create a catalog ID from a title."""
    s = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    return s[:60]


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Scrape myinstants India section")
    parser.add_argument("--max-pages", type=int, default=50, help="Max pages to scrape")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between page requests (seconds)")
    parser.add_argument("--download-delay", type=float, default=0.5, help="Delay between MP3 downloads (seconds)")
    parser.add_argument("--target", type=int, default=500, help="Target number of clips to collect")
    parser.add_argument("--index", type=str, default=INDEX_URL, help="Index URL to scrape")
    args = parser.parse_args()

    STAGE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    all_clips = []
    seen_slugs = set()

    print(f"Scraping up to {args.max_pages} pages of myinstants India section...")
    print(f"Target: {args.target} clips\n")

    for page in range(1, args.max_pages + 1):
        url = args.index if page == 1 else f"{args.index}?page={page}"
        print(f"[Page {page}] {url}")
        html = fetch(url)
        if not html:
            print(f"  [SKIP] failed to fetch page {page}")
            continue

        clips = extract_clips_from_index(html)
        new_clips = [c for c in clips if c["slug"] not in seen_slugs]
        for c in new_clips:
            seen_slugs.add(c["slug"])
        all_clips.extend(new_clips)

        print(f"  Found {len(clips)} clips, {len(new_clips)} new (total unique: {len(all_clips)})")

        if len(all_clips) >= args.target:
            print(f"\nReached target of {args.target} clips. Stopping.")
            break

        time.sleep(args.delay)

    print(f"\nTotal unique clips: {len(all_clips)}")

    # Load existing catalog IDs to skip duplicates
    existing_ids = load_existing_ids()
    print(f"Existing catalog IDs: {len(existing_ids)}")

    # Download MP3s
    manifest = []
    catalog_entries = []
    downloaded = 0
    skipped = 0
    skipped_dup_id = 0

    for i, clip in enumerate(all_clips, 1):
        if downloaded >= args.target:
            break

        slug = clip["slug"]
        title = clip["title"]
        mp3_url = clip["mp3_url"]

        # Check if already downloaded
        dest = AUDIO_DIR / f"{slug}.mp3"
        if dest.exists():
            print(f"[{i}/{len(all_clips)}] [skip] {slug}.mp3 already exists")
            skipped += 1
            manifest.append([slug, title, clip["page_url"], mp3_url, "skipped-exists"])
            continue

        # Check if catalog ID already exists
        cat_id = f"hindi-{slugify_for_id(title)}"
        if cat_id in existing_ids:
            print(f"[{i}/{len(all_clips)}] [skip] {cat_id} already in catalog")
            skipped_dup_id += 1
            manifest.append([slug, title, clip["page_url"], mp3_url, "skipped-dup-id"])
            continue

        print(f"[{i}/{len(all_clips)}] downloading: {title} ({slug})")
        ok = download_mp3(mp3_url, dest)
        if ok:
            downloaded += 1
            status = "ok"

            # Generate catalog entry
            entry = {
                "id": cat_id,
                "title": title,
                "language": "hindi",
                "region": "india",
                "mood": ["comic"],
                "source": "myinstants.com",
                "source_url": clip["page_url"],
                "source_timestamp_seconds": None,
                "file": f"audios/hindi/{slug}.mp3",
                "download_url": f"https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/{slug}.mp3",
                "duration_seconds": 0.0,  # fill in after ffprobe
                "format": "mp3",
                "sample_rate_hz": 44100,
                "tags": ["hindi", "meme", "myinstants", "extracted"],
                "search_phrases": [
                    {"text": slug.replace('-', ' '), "script": "hinglish", "meaning": title},
                    {"text": title, "script": "english", "meaning": title}
                ],
                "contributor": "myinstants scrape",
                "license": "fair-use",
                "commercial_use": False,
                "attribution_required": True,
                "rights_notes": f"Scraped from myinstants.com India section: {clip['page_url']}. Rights status unknown — verify before commercial use.",
                "added_at": "",
            }
            catalog_entries.append(entry)
            manifest.append([slug, title, clip["page_url"], mp3_url, "ok"])
        else:
            status = "failed"
            manifest.append([slug, title, clip["page_url"], mp3_url, "failed"])

        time.sleep(args.download_delay)

    # Write manifest
    with open(MANIFEST_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["slug", "title", "page_url", "mp3_url", "status"])
        writer.writerows(manifest)

    # Write catalog fragment
    fragment = {
        "version": "1.2.0",
        "voices": catalog_entries,
    }
    with open(CATALOG_FRAGMENT_PATH, "w", encoding="utf-8") as f:
        json.dump(fragment, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"SCRAPE COMPLETE")
    print(f"{'='*60}")
    print(f"Clips discovered: {len(all_clips)}")
    print(f"Downloaded: {downloaded}")
    print(f"Skipped (exists): {skipped}")
    print(f"Skipped (dup ID): {skipped_dup_id}")
    print(f"Failed: {len(all_clips) - downloaded - skipped - skipped_dup_id}")
    print(f"\nAudio files: {AUDIO_DIR}")
    print(f"Manifest: {MANIFEST_PATH}")
    print(f"Catalog fragment: {CATALOG_FRAGMENT_PATH}")
    print(f"\nNext steps:")
    print(f"1. Review downloaded files in {AUDIO_DIR}")
    print(f"2. Run ffprobe to get durations, update catalog_fragment.json")
    print(f"3. Copy approved files to medio/audios/hindi/")
    print(f"4. Merge catalog entries into medio/catalog.json")
    print(f"5. Run python scripts/validate_catalog.py")


if __name__ == "__main__":
    main()
