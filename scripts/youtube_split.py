#!/usr/bin/env python3
"""
YouTube compilation -> individual meme voices for Medio.

1. Downloads audio from a YouTube video via yt-dlp
2. Splits into individual clips using ffmpeg silence detection
3. Generates catalog entries for each clip
4. Stages everything in /tmp/medio_youtube/ for review/merge

Usage:
    python scripts/youtube_split.py "https://youtu.be/XXXX" \
        --title "Video title" --language hindi --mood comic
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

BASE = Path("/tmp/medio_youtube")
AUDIO_DIR = BASE / "audios"
CATALOG_FRAGMENT_PATH = BASE / "catalog_fragment.json"

MEDIO_REPO = Path("/mnt/d/vs_code/medio")
MEDIO_CATALOG = MEDIO_REPO / "catalog.json"


def run(cmd, **kwargs):
    """Run a command, return (returncode, stdout, stderr)."""
    result = subprocess.run(cmd, capture_output=True, text=True, **kwargs)
    return result.returncode, result.stdout, result.stderr


def download_audio(url, out_dir):
    """Download best audio from YouTube video. Returns (audio_path, video_info) or (None, None)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out_tmpl = str(out_dir / "%(id)s.%(ext)s")

    rc, out, err = run([
        "yt-dlp",
        "--js-runtimes", "node",
        "--remote-components", "ejs:github",
        "-x", "--audio-format", "mp3", "--audio-quality", "0",
        "-o", out_tmpl,
        "--print-json",
        url,
    ])

    if rc != 0:
        print(f"  [ERR] yt-dlp failed: {err.strip()}", file=sys.stderr)
        return None, None

    # Parse the last JSON line (yt-dlp prints one JSON per line with --print-json)
    info = None
    for line in out.strip().splitlines():
        try:
            info = json.loads(line)
        except json.JSONDecodeError:
            pass

    # Find the downloaded file
    files = list(out_dir.glob("*.mp3"))
    if not files:
        print("  [ERR] No MP3 downloaded", file=sys.stderr)
        return None, None
    audio_path = files[0]
    return audio_path, info


def detect_silence(audio_path, min_silence_len=0.3, silence_thresh=-40):
    """Use ffmpeg silencedetect to find silent periods. Returns list of (start, end) silence."""
    rc, out, err = run([
        "ffmpeg", "-i", str(audio_path),
        "-af", f"silencedetect=n={silence_thresh}dB:d={min_silence_len}",
        "-f", "null", "-",
    ])

    silence_events = []
    # Parse ffmpeg silencedetect output
    silence_start = None
    for line in err.splitlines():
        m_start = re.search(r"silence_start: ([\d.]+)", line)
        m_end = re.search(r"silence_end: ([\d.]+)", line)
        if m_start:
            silence_start = float(m_start.group(1))
        if m_end and silence_start is not None:
            silence_events.append((silence_start, float(m_end.group(1))))
            silence_start = None

    return silence_events


def split_into_clips(audio_path, silence_events, min_clip_duration=0.5, max_clip_duration=15):
    """
    Convert silence events into non-silent clip boundaries.
    Returns list of (start, end) timestamps.
    """
    # Get total duration
    rc, out, err = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
    ])
    try:
        total_duration = float(out.strip())
    except ValueError:
        print("  [ERR] Could not get duration from ffprobe", file=sys.stderr)
        return []

    # Build clip boundaries from silence gaps
    # A clip is the audio BETWEEN silence periods
    boundaries = [0.0]
    for silence_start, silence_end in silence_events:
        # The non-silent part ends where silence starts
        if silence_start - boundaries[-1] >= min_clip_duration:
            boundaries.append(round(silence_start, 3))
        # Resume after silence ends
        boundaries.append(round(silence_end, 3))

    boundaries.append(round(total_duration, 3))

    # Create clip (start, end) pairs from consecutive boundaries
    clips = []
    for i in range(len(boundaries) - 1):
        start = boundaries[i]
        end = boundaries[i + 1]
        dur = end - start
        if dur >= min_clip_duration and dur <= max_clip_duration:
            clips.append((round(start, 3), round(end, 3)))
        elif dur > max_clip_duration:
            # Split long clips into max_clip_duration chunks
            chunks = int(dur / max_clip_duration) + 1
            chunk_dur = dur / chunks
            for c in range(chunks):
                cs = round(start + c * chunk_dur, 3)
                ce = round(min(start + (c + 1) * chunk_dur, end), 3)
                if ce - cs >= min_clip_duration:
                    clips.append((cs, ce))

    return clips


def extract_clips(audio_path, clips, out_dir, video_id):
    """Extract each clip as a separate MP3 file. Returns list of file paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    extracted = []
    for i, (start, end) in enumerate(clips):
        out_file = out_dir / f"{video_id}-clip-{i+1:03d}.mp3"
        rc, _, err = run([
            "ffmpeg", "-y", "-i", str(audio_path),
            "-ss", str(start), "-to", str(end),
            "-c", "copy", str(out_file),
        ])
        if rc == 0 and out_file.exists() and out_file.stat().st_size > 0:
            extracted.append(out_file)
        else:
            print(f"  [WARN] Failed to extract clip {i+1}: {start}-{end}", file=sys.stderr)
    return extracted


def slugify_for_id(title):
    s = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    return s[:60]


def load_existing_ids():
    if MEDIO_CATALOG.exists():
        try:
            cat = json.loads(MEDIO_CATALOG.read_text(encoding="utf-8"))
            return {v["id"] for v in cat.get("voices", [])}
        except Exception:
            return set()
    return set()


def main():
    parser = argparse.ArgumentParser(description="Split YouTube compilation into Medio voices")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("--title", default="YouTube clip", help="Video title")
    parser.add_argument("--language", default="hindi", help="Language code")
    parser.add_argument("--mood", default="comic", help="Mood tag")
    parser.add_argument("--region", default="india", help="Region")
    parser.add_argument("--min-silence", type=float, default=0.3, help="Min silence length (seconds)")
    parser.add_argument("--silence-thresh", type=float, default=-40, help="Silence threshold (dB)")
    parser.add_argument("--min-clip", type=float, default=0.5, help="Min clip duration (seconds)")
    parser.add_argument("--max-clip", type=float, default=15, help="Max clip duration (seconds)")
    args = parser.parse_args()

    print(f"=== YouTube Split for Medio ===")
    print(f"URL: {args.url}")
    print(f"Output dir: {BASE}")

    # Step 1: Download audio
    print("\n[1/4] Downloading audio from YouTube...")
    audio_path, info = download_audio(args.url, BASE)
    if not audio_path:
        print("Failed to download audio. Aborting.")
        return 1

    video_id = info.get("id", "unknown") if info else "unknown"
    video_title = info.get("title", args.title) if info else args.title
    print(f"  Video: {video_title}")
    print(f"  Audio: {audio_path} ({audio_path.stat().st_size / 1024 / 1024:.1f} MB)")

    # Step 2: Detect silence
    print(f"\n[2/4] Detecting silence (min_silence={args.min_silence}s, thresh={args.silence_thresh}dB)...")
    silence_events = detect_silence(audio_path, args.min_silence, args.silence_thresh)
    print(f"  Found {len(silence_events)} silence events")

    # Step 3: Split into clips
    print(f"\n[3/4] Splitting into clips (min={args.min_clip}s, max={args.max_clip}s)...")
    clips = split_into_clips(audio_path, silence_events, args.min_clip, args.max_clip)
    print(f"  Identified {len(clips)} potential clips")

    # Step 4: Extract clips
    clips_dir = AUDIO_DIR / video_id
    print(f"\n[4/4] Extracting clips to {clips_dir}...")
    extracted = extract_clips(audio_path, clips, clips_dir, video_id)
    print(f"  Successfully extracted {len(extracted)} clips")

    # Load existing catalog IDs
    existing_ids = load_existing_ids()
    print(f"\nExisting catalog IDs: {len(existing_ids)}")

    # Generate catalog entries
    entries = []
    added = 0
    skipped = 0
    for i, (start, end) in enumerate(clips):
        clip_file = clips_dir / f"{video_id}-clip-{i+1:03d}.mp3"
        if not clip_file.exists():
            continue

        # Get duration via ffprobe
        rc, out, err = run([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(clip_file),
        ])
        try:
            duration = round(float(out.strip()), 3)
        except ValueError:
            duration = round(end - start, 3)

        # Generate a unique ID
        base_slug = slugify_for_id(f"{args.title}-clip-{i+1}")
        cat_id = f"{args.language}-{base_slug}"

        if cat_id in existing_ids:
            skipped += 1
            continue

        entry = {
            "id": cat_id,
            "title": f"{args.title} — Clip {i+1}",
            "language": args.language,
            "region": args.region,
            "mood": [args.mood],
            "source": "youtube",
            "source_url": args.url,
            "source_timestamp_seconds": round(start, 3),
            "file": f"audios/hindi/{video_id}-clip-{i+1:03d}.mp3",
            "download_url": f"https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/{video_id}-clip-{i+1:03d}.mp3",
            "duration_seconds": duration,
            "format": "mp3",
            "sample_rate_hz": 44100,
            "tags": [args.language, "meme", "youtube", "extracted", args.mood],
            "search_phrases": [
                {"text": f"{args.title} clip {i+1}", "script": "english", "meaning": args.title},
                {"text": base_slug.replace('-', ' '), "script": "hinglish", "meaning": args.title},
            ],
            "contributor": "youtube extraction",
            "license": "fair-use",
            "commercial_use": False,
            "attribution_required": True,
            "rights_notes": f"Extracted from YouTube video: {args.url} (timestamp {start}s-{end}s). Rights status unknown — verify before commercial use.",
            "added_at": date.today().isoformat(),
        }
        entries.append(entry)
        existing_ids.add(cat_id)
        added += 1

    # Write catalog fragment
    fragment = {"version": "1.2.0", "voices": entries}
    CATALOG_FRAGMENT_PATH.write_text(json.dumps(fragment, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\n=== RESULTS ===")
    print(f"Clips extracted: {len(extracted)}")
    print(f"Catalog entries: {added} new, {skipped} skipped (duplicates)")
    print(f"Catalog fragment: {CATALOG_FRAGMENT_PATH}")
    print(f"\nNext steps:")
    print(f"1. Review extracted clips in {clips_dir}")
    print(f"2. Copy approved files to medio/audios/hindi/")
    print(f"3. Merge catalog entries into medio/catalog.json")
    print(f"4. Run python scripts/validate_catalog.py")

    return 0


if __name__ == "__main__":
    sys.exit(main())
