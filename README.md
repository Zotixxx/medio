# Medio — Indian Meme-Voice Library for AI Agents & Video Editors

A crowdsourced, machine-readable collection of Indian meme voices (dialogue clips, one-liners, regional soundbites) that AI video-editing agents and human editors can discover, download, and drop into CapCut, DaVinci Resolve, Concatenators, and other tools — via an MCP server, direct HTTP, or a static JSON catalog.

> "Meme voices" = short, iconic Indian audio clips (movies, web series, news, political soundbites, regional memes) that editors insert into videos for comic or dramatic effect.

---

## The problem

AI agentic video tools (MCP clients, Skydive, CapCut plugins, DaVinci Resolve scripts) can cut, caption, and render video, but they still need a human to:

1. Find the right audio / meme voice
2. Download it
3. Import it into the timeline

This repo solves step 1–2 by giving agents a **discoverable, indexed, downloadable library of Indian meme voices** with per-language tags, source attribution, duration, and a clean download URL.

---

## What's in this repo

| Folder | Purpose |
|--------|---------|
| `audios/` | The actual `.mp3`/`.wav` clips, organized by language |
| `catalog.json` | Machine-readable index of every voice (title, language, mood, source, duration, download URL, tags) |
| `mcp-server/` | Model Context Protocol server so Claude / other agents can query the catalog via `mcp://` tools |
| `scripts/` | Harvesting, validation, and upload helper scripts |
| `docs/` | Promotion guide, contributor guide, and platform integration notes |

---

## Quick start

### 1. Clone / initialize

```bash
git init medio
cd medio
# (then add your remote and push)
```

### 2. Add your first voice

1. Place the audio file in `audios/<language>/`, e.g. `audios/hindi/hero-entry.mp3`
2. Add an entry to `catalog.json` (schema below)
3. Commit and push

### 3. Run the MCP server (so agents can use it)

```bash
cd mcp-server
npm install
node server.js
```

The server exposes tools like `search_voices(language, mood, keyword)` and `download_voice(id)` that any MCP client (Claude Desktop, Cursor, Windsurf, etc.) can call.

---

## Catalog schema (`catalog.json`)

Each voice is one object:

```json
{
  "id": "hindi-hero-entry-001",
  "title": "Hero Entry Dialogue",
  "language": "hindi",
  "region": "north-india",
  "mood": ["dramatic", "entry"],
  "source": "Movie: XYZ (2023)",
  "source_url": "https://youtube.com/watch?v=...",
  "file": "audios/hindi/hero-entry.mp3",
  "download_url": "https://raw.githubusercontent.com/<you>/medio/main/audios/hindi/hero-entry.mp3",
  "duration_seconds": 4.2,
  "format": "mp3",
  "sample_rate_hz": 44100,
  "tags": ["bollywood", "entry", "mass"],
  "contributor": "@yourhandle",
  "license": "fair-use / creative-commons / public-domain",
  "added_at": "2026-12-30"
}
```

**Languages supported:** hindi, tamil, telugu, bengali, marathi, gujarati, kannada, malayalam, punjabi, other.

**Moods:** dramatic, comic, sarcastic, emotional, entry, villain, mass, romantic, news, political, devotional, other.

**Search phrases** (`search_phrases` array): the actual words spoken in the clip, so agents can find a voice by what the user types. Each phrase has:
- `text` — the spoken words (in Devanagari, Hinglish, Tamil, Telugu, Bengali, etc.)
- `script` — `devanagari`, `hinglish`, `english`, `tamil`, `telugu`, `bengali`, `marathi`, `gujarati`, `kannada`, `malayalam`, or `punjabi`
- `meaning` — English translation for context

Example: a user types **"ammi bacha le"** (Hinglish) or **"अम्मी बचा ले"** (Devanagari) or **"mother save me"** (English), and the MCP server's `search_voices` tool returns the matching clip.


---

## How agents use it (MCP server)

The `mcp-server/` folder contains a Node.js MCP server. Once running, an AI editor can ask:

> "Find a funny Tamil mass voice under 5 seconds for a reel intro."

and the server returns matching entries from `catalog.json` with direct download URLs. The agent then downloads the clip and inserts it into the timeline in CapCut / DaVinci Resolve / Concatenator / Skydive.

See `mcp-server/README.md` for the full tool list and setup.

---

## Collecting the audios (without doing it all yourself)

You do **not** need to record or rip every clip yourself. Use a mix:

| Source | How | Notes |
|--------|-----|-------|
| **YouTube / Instagram reels** | Download with `yt-dlp` or browser extensions | Check copyright; prefer short fair-use clips |
| **Telegram / WhatsApp meme groups** | Indian meme groups share dialogue MP3s daily | Great for regional (Tamil, Telugu, Bhojpuri) clips |
| **Community submissions** | GitHub Issues with a "voice submission" template | Let contributors upload clips directly |
| **Screen/audio recording** | Record dialogue from OTT platforms | Only for personal/fair-use cataloging |
| **Existing meme soundboards** | Public domain / CC soundboards | Verify license before adding |

### Harvesting script

`scripts/harvest.py` (skeleton included) helps you batch-download from a list of URLs and normalize them to 44.1 kHz MP3:

```bash
python scripts/harvest.py urls.txt
```

---

## Do you need to make content?

**No — and you shouldn't try to do it all.** Your job is to be the *curator and index*, not the sole content creator.

To keep this going alongside your other projects:

1. **Seed it yourself with 20–50 clips** (one evening's work) so the repo isn't empty.
2. **Open issues for submissions** — ask friends, meme pages, and WhatsApp groups to contribute.
3. **Pin a "most wanted" list** in the README so people know what gaps to fill.
4. **Automate** — run the harvester on a cron once a week against a handful of known meme channels.

Spend your energy on the catalog structure and MCP server, not on recording voices.

---

## Promotion plan (low effort, high reach)

Since you have other projects, promote in bursts, not continuously:

### Phase 1 — Seed (Week 1)
- Add 30–50 voices across Hindi, Tamil, Telugu.
- Write a short demo video (2 min) showing an AI agent picking a meme voice and inserting it into a timeline.
- Post the demo on LinkedIn, X (Twitter), and Instagram Reels with #IndianMemeVoices #AIVideo #MCP.

### Phase 2 — Community (Week 2–4)
- Create a GitHub Issue template: "Submit a meme voice."
- Share in Indian creator Discords, WhatsApp meme groups, and r/india, r/IndianMemes.
- Ask 3–5 Indian meme pages to shout out the repo in exchange for being listed as a source.

### Phase 3 — Agent ecosystem (Month 2)
- Publish the MCP server to npm / GitHub so Cursor, Windsurf, and Claude Desktop users can install it.
- Write a 5-minute tutorial: "Add meme voices to your AI video editor via MCP."
- Submit to MCP server directories (glama, mcp.so, etc.) and AI tool newsletters.

### Phase 4 — Scale (ongoing)
- Add a "voice of the week" highlight.
- Accept sponsorships from Indian meme pages or audio tool brands.
- Keep the catalog under 5 MB per language so it stays cloneable on slow connections.

---

## Legal / copyright disclaimer

This repo indexes short meme clips. **Do not upload full songs or full movie dialogues.** Keep clips under ~10 seconds, attribute sources, and add a `license` field to every entry. Contributors are responsible for the rights to what they submit. Add a `LICENSE` file and a `CONTRIBUTING.md` before going public.

---

## Next steps for you

1. **Today:** Seed `audios/hindi/` with 5–10 clips and write their `catalog.json` entries.
2. **This week:** Scaffold the MCP server in `mcp-server/` and test it with a Claude Desktop MCP client.
3. **Next week:** Record a 2-minute demo and post it; open the "submit a voice" issue template.

Want me to write the `catalog.json` schema validation script, the MCP server code, or the GitHub issue template next?