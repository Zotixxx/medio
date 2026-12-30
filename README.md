# 🎙️ Medio — Indian Meme-Voice Library for AI Agents

A collection of short Indian meme voices (dialogue clips, one-liners, regional soundbites) that AI video-editing agents can discover and use automatically.

---

## What Medio is

When an AI agent edits your video (in CapCut, DaVinci Resolve, Skydive, or any MCP-enabled tool), it still needs to find and download the right meme voice. Medio is a library of Indian meme voices with a machine-readable catalog, so the agent can look up a voice by what you say and download it — without you searching manually.

---

## How to use it (no setup needed)

Just give your AI agent the link to this repository:

```
https://github.com/Zotixxx/medio
```

and tell it something like:

> "Find a funny Hindi meme voice under 5 seconds for my reel intro."

The agent will:

1. Open the Medio catalog
2. Search for a matching voice
3. Download the audio file
4. Insert it into your video timeline

No configuration, no installation, no API keys.

---

## What's inside

| Folder | Purpose |
|--------|---------|
| `audios/` | The actual `.mp3` voice clips, organized by language |
| `catalog.json` | The index the agent reads — every voice with its title, language, mood, duration, and download link |
| `mcp-server/` | Optional MCP server (for agents that connect via Model Context Protocol) |

---

## How agents find voices

Every voice in the catalog has searchable phrases — the actual words spoken. So if you say:

- **"ammi bacha le"** → finds Hindi clips with that phrase
- **"अम्मी बचा ले"** (Devanagari) → same clips
- **"mother save me"** (English) → same clips

The agent matches your words against the catalog and picks the right clip.

---

## Quick start

### If you just want to use it

Give the agent the repo link:

```
https://github.com/Zotixxx/medio
```

Then ask it to find and use a meme voice. That's it.

### If you want to add a new voice

1. Put your audio file (under 10 seconds) in `audios/<language>/`
2. Add an entry to `catalog.json` with at least one searchable phrase
3. Run `python scripts/validate_catalog.py` to check it
4. Commit and push

See `CONTRIBUTING.md` for the full submission guide.

---

## Repo contents

```
medio/
├── audios/          # Voice clips by language (hindi, tamil, telugu, ...)
├── catalog.json     # Machine-readable voice index
├── mcp-server/      # MCP server for agent integration
├── scripts/         # add_voice.py and validate_catalog.py
├── CONTRIBUTING.md  # How to submit voices
└── LICENSE          # MIT + audio disclaimer
```

---

## ⚖️ Notes

- Keep clips short (under ~10 seconds preferred).
- Every voice must have a source URL and a license (`fair-use`, `creative-commons`, `public-domain`, or `other`).
- Every voice must have at least one searchable phrase so agents can find it.

---

**Repo:** https://github.com/Zotixxx/medio
