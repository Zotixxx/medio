# 🎙️ Medio — Indian Meme-Voice Library for AI Agents

A collection of **1018+ short Indian meme voices** (dialogue clips, one-liners, regional soundbites) that AI video-editing agents can discover and use automatically.

---

## What Medio is

When an AI agent edits your video (in CapCut, DaVinci Resolve, Skydive, or any MCP-enabled tool), it still needs to find and download the right meme voice. Medio is a library of Indian meme voices with a machine-readable catalog, so the agent can look up a voice by what you say and download it — without you searching manually.

**Repo:** https://github.com/Zotixxx/medio

**Audio storage:** MP3s live in `audios/<language>/` and are served via raw GitHub URLs. Plan to migrate to a separate CDN once the library grows beyond ~500 clips.

---

## Two ways to use it

### Option 1: Use the static catalog (no setup)

Give your AI agent the repo link:

```
https://github.com/Zotixxx/medio
```

and tell it:

> "Find a funny Hindi meme voice under 5 seconds for my reel intro."

The agent will open the catalog, search for a matching voice, download the audio file, and insert it into your timeline. No configuration, no installation.

### Option 2: Connect the MCP server (for agentic editors)

If your agent connects via the **Model Context Protocol**, add Medio as an MCP server.

**Copy-paste into your MCP client config** (Claude Desktop, Cursor, Windsurf, etc.):

```json
{
  "mcpServers": {
    "medio": {
      "command": "node",
      "args": ["/absolute/path/to/medio/mcp-server/server.js"]
    }
  }
}
```

The server exposes `list_voices`, `search_voices`, `get_voice`, `download_voice`, and `random_voice`.

---

## How agents find voices

Every voice has `search_phrases` — the actual words spoken, in multiple scripts and spelling variants.

| User types | Matches |
|------------|---------|
| `"ammi bacha le"` (Hinglish) | Hindi clips with that phrase |
| `"ammi bacha le re"` (Hinglish, with emphasis) | Same clips |
| `"अम्मी बचा ले"` (Devanagari) | Same clips |
| `"mother save me"` (English) | Same clips |

The agent matches your words against `search_phrases[*].text` and picks the right clip.

---

## What's inside each voice entry

| Field | What it is |
|-------|------------|
| `title` | Meaningful name (e.g. "Ammi Bacha Le — Hero Entry") |
| `language` | hindi, tamil, telugu, bengali, marathi, gujarati, kannada, malayalam, punjabi, other |
| `mood` | dramatic, comic, sarcastic, emotional, entry, villain, mass, romantic, news, political, devotional, other |
| `duration_seconds` | Clip length (under ~10 seconds preferred) |
| `search_phrases` | Spoken words in devanagari / hinglish / english / regional scripts |
| `download_url` | Direct raw GitHub URL the agent can fetch |
| `license` | fair-use, creative-commons, public-domain, or other |
| `commercial_use` | true/false — can be used in commercial videos |
| `attribution_required` | true/false — must credit the original creator |
| `rights_notes` | Provenance, source, timestamp, permission evidence |
| `source_url` | Original source (YouTube, Instagram, etc.) |

---

## Quick start

### If you just want to use it

Give the agent the repo link:

```
https://github.com/Zotixxx/medio
```

Then ask it to find and use a meme voice. That's it.

### If you want to connect via MCP

1. Clone the repo: `git clone https://github.com/Zotixxx/medio.git`
2. Add the MCP config above to your agent
3. Ask the agent to search Medio first before searching the web

### If you want to add a new voice

1. Put your audio file (under 10 seconds) in `audios/<language>/`
2. Add an entry to `catalog.json` with all required fields and at least one searchable phrase
3. Run `python scripts/validate_catalog.py` to check it
4. Commit and push

See `CONTRIBUTING.md` for the full submission guide.

---

## ⚖️ Notes

- Keep clips short (under ~10 seconds preferred).
- Every voice must have a source URL and a license.
- Every voice must have at least one searchable phrase so agents can find it.
- "Fair use" is not a blanket reuse license — check `commercial_use`, `attribution_required`, and `rights_notes` before using a clip commercially.
