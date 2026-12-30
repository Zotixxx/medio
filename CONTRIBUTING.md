# Contributing to Medio

Gracias — we welcome voices, fixes, and promotion help.

## What every voice submission needs

A submission is **incomplete** unless it includes **both**:

| Required | What it is |
|----------|------------|
| **Audio file** | Short clip (under ~10 seconds), placed in `audios/<language>/` |
| **Catalog entry** | One object in `catalog.json` following the schema below |
| **At least one searchable phrase** | `search_phrases[].text` — the actual words spoken, so agents can find it |

### Why a searchable phrase is mandatory

AI video agents find voices by typing what is spoken (e.g. `"ammi bacha le"`, `"अम्मी बचा ले"`, `"mother save me"`). Without a `search_phrases` entry, the MCP server cannot match the clip, and it will never be used.

---

## Catalog entry schema (required fields)

```json
{
  "id": "hindi-ammi-bacha-le-001",
  "title": "Ammi Bacha Le — Trending Meme",
  "language": "hindi",
  "region": "india",
  "mood": ["comic"],
  "source": "YouTube: TOP 10 Trending memes sounds",
  "source_url": "https://youtu.be/hFlw4XCWEuU",
  "source_timestamp_seconds": null,
  "file": "audios/hindi/trending-meme-1.mp3",
  "download_url": "https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-1.mp3",
  "duration_seconds": 5.832,
  "format": "mp3",
  "sample_rate_hz": 44100,
  "tags": ["hindi", "meme", "trending", "funny"],
  "search_phrases": [
    { "text": "अम्मी बचा ले", "script": "devanagari", "meaning": "Ammi, save me" },
    { "text": "ammi bacha le", "script": "hinglish", "meaning": "Ammi, save me" },
    { "text": "ammi bacha le re", "script": "hinglish", "meaning": "Ammi, save me (with emphasis)" }
  ],
  "contributor": "@yourhandle",
  "license": "fair-use",
  "commercial_use": false,
  "attribution_required": true,
  "rights_notes": "Short clip from YouTube compilation. Fair-use claim; verify rights before commercial use.",
  "added_at": "2026-12-30"
}
```

**Required fields:** `id`, `title`, `language`, `file`, `download_url`, `duration_seconds`, `tags`, `search_phrases` (min 1 entry), `license`, `commercial_use`, `attribution_required`, `rights_notes`, `added_at`.

**Supported `script` values:** `devanagari`, `hinglish`, `english`, `tamil`, `telugu`, `bengali`, `marathi`, `gujarati`, `kannada`, `malayalam`, `punjabi`.

**Supported languages:** hindi, tamil, telugu, bengali, marathi, gujarati, kannada, malayalam, punjabi, other.

**Supported moods:** dramatic, comic, sarcastic, emotional, entry, villain, mass, romantic, news, political, devotional, other.

**Rights fields:**
- `commercial_use` (boolean) — can this be used in commercial videos?
- `attribution_required` (boolean) — must the original creator be credited?
- `rights_notes` (string) — provenance, original source, timestamp, permission evidence

---

## AI-agent-friendly contribution (recommended for bots)

If you are an AI agent or scripting a bot, use this flow:

### Option A — GitHub Issue (easiest)

Open an issue using the template at `.github/ISSUE_TEMPLATE/voice-submission.yml`. Fill every field. Attach the audio file to the issue or provide a public URL. A maintainer will merge it into `catalog.json` and `audios/`.

### Option B — Pull Request (programmatic)

1. Fork `Zotixxx/medio`
2. Add the audio file to `audios/<language>/`
3. Append the catalog entry to `catalog.json` (all required fields present, `search_phrases` has at least one item)
4. Run validation: `python scripts/validate_catalog.py`
5. Open a Pull Request

### Option C — Direct contribution script

AI agents can run:

```bash
python scripts/add_voice.py \
  --audio audios/hindi/my-clip.mp3 \
  --id hindi-my-clip-001 \
  --title "My Clip" \
  --language hindi \
  --mood comic \
  --source "YouTube: ..." \
  --source_url "https://youtu.be/..." \
  --search_phrase "अम्मी बचा le" --script devanagari --meaning "Ammi, save me" \
  --search_phrase "ammi bacha le" --script hinglish --meaning "Ammi, save me" \
  --tags hindi,meme,funny \
  --license fair-use \
  --contributor @yourhandle
```

The script validates required fields, checks `search_phrases` is non-empty, normalizes the entry, appends it to `catalog.json`, and reports success.

---

## Submission template (use this in your PR or issue description)

```
- Title:
- Language:
- Mood:
- Source (movie / reel / page):
- Source URL:
- Duration (seconds):
- License (fair-use / CC / public-domain):
- Tags:
- Search phrase 1 (text | script | meaning):
- Search phrase 2 (text | script | meaning): [optional]
- Audio file: [attached or URL]
- Contributor handle:
```

## Rules

- Keep clips **short** (under 10 seconds preferred). No full songs, no full movie dialogues.
- Always **attribute the source** (`source` + `source_url`).
- Fill in the `license` field for every entry.
- Use one of the supported languages, moods, and scripts.
- Keep filenames lowercase, kebab-case, no spaces.
- **`search_phrases` must contain at least one entry** — without it the clip is undiscoverable.
- Don't submit anything hateful, harassing, or that infringes on personal rights.

## Validation

Before opening a PR, run:

```bash
python scripts/validate_catalog.py
```

It checks that every voice has all required fields, `search_phrases` is non-empty, the audio file exists, and durations match.
