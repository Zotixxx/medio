# 🎙️ Medio — Indian Meme-Voice Library for AI Agents & Video Editors

> A crowdsourced, machine-readable collection of **Indian meme voices** (dialogue clips, one-liners, regional soundbites) that AI video-editing agents and human editors can discover, download, and drop into **CapCut, DaVinci Resolve, Concatenator, Skydive**, and other tools — via an **MCP server**, direct HTTP, or a static JSON catalog.

---

## ✨ What Medio solves

AI agentic video tools (MCP clients, Skydive, CapCut plugins, DaVinci Resolve scripts) can cut, caption, and render video — but they still need a human to:

1. 🔍 **Find** the right audio / meme voice
2. ⬇️ **Download** it
3. 📥 **Import** it into the timeline

Medio solves steps 1–2 by giving agents a **discoverable, indexed, downloadable library of Indian meme voices** with per-language tags, source attribution, duration, and a clean download URL.

---

## 🗂️ Repository structure

```
medio/
├── 📂 audios/                 # Audio clips organized by language
│   ├── hindi/
│   ├── tamil/
│   ├── telugu/
│   ├── bengali/
│   ├── marathi/
│   ├── gujarati/
│   ├── kannada/
│   ├── malayalam/
│   ├── punjabi/
│   └── other/
├── 📄 catalog.json            # Machine-readable voice index
├── 📄 mcp-server/server.js    # MCP server for AI agents
├── 📄 scripts/add_voice.py    # AI-agent-friendly voice submission CLI
├── 📄 scripts/validate_catalog.py  # Pre-commit validation
├── 📄 CONTRIBUTING.md         # How to contribute voices
├── 📄 LICENSE                 # MIT + audio disclaimer
└── 📂 .github/ISSUE_TEMPLATE/ # Voice submission template
```

---

## 🎧 Current voice collection

| # | Voice ID | Title | Language | Mood | Duration | Preview |
|---|----------|-------|----------|------|----------|---------|
| 1 | `hindi-hero-entry-001` | Hero Entry Dialogue | Hindi | dramatic, entry | 4.2s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/hero-entry.mp3) |
| 2 | `tamil-mass-001` | Tamil Mass Intro | Tamil | mass, entry | 3.8s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/tamil/mass-intro.mp3) |
| 3 | `telugu-dialogue-001` | Iconic Telugu Dialogue | Telugu | dramatic, mass | 5.1s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/telugu/iconic-dialogue.mp3) |
| 4 | `bengali-meme-001` | Bengali Meme Soundbite | Bengali | comic, sarcastic | 2.4s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/bengali/meme-soundbite.mp3) |
| 5 | `punjabi-dialogue-001` | Punjabi Dialogue One-Liner | Punjabi | comic, mass | 3.0s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/punjabi/one-liner.mp3) |
| 6 | `hindi-trending-meme-1` | Trending Meme Sound 1 | Hindi | comic | 5.83s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-1.mp3) |
| 7 | `hindi-trending-meme-2` | Trending Meme Sound 2 | Hindi | comic | 2.30s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-2.mp3) |
| 8 | `hindi-trending-meme-3` | Trending Meme Sound 3 | Hindi | comic | 6.65s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-3.mp3) |
| 9 | `hindi-trending-meme-4` | Trending Meme Sound 4 | Hindi | comic | 2.02s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-4.mp3) |
| 10 | `hindi-trending-meme-5` | Trending Meme Sound 5 | Hindi | comic | 10.03s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-5.mp3) |
| 11 | `hindi-trending-meme-6` | Trending Meme Sound 6 | Hindi | comic | 3.46s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-6.mp3) |
| 12 | `hindi-trending-meme-7` | Trending Meme Sound 7 | Hindi | comic | 2.38s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-7.mp3) |
| 13 | `hindi-trending-meme-8` | Trending Meme Sound 8 | Hindi | comic | 2.02s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-8.mp3) |
| 14 | `hindi-trending-meme-9` | Trending Meme Sound 9 | Hindi | comic | 5.83s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-9.mp3) |
| 15 | `hindi-trending-meme-10` | Trending Meme Sound 10 | Hindi | comic | 2.59s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-10.mp3) |
| 16 | `hindi-trending-meme-11` | Trending Meme Sound 11 | Hindi | comic | 3.53s | [Listen](https://raw.githubusercontent.com/Zotixxx/medio/main/audios/hindi/trending-meme-11.mp3) |

> 💡 Click the **Listen** links to hear each clip directly from GitHub.

---

## 🤖 How AI agents use it (MCP server)

The `mcp-server/` folder contains a **Model Context Protocol** server. Once running, any MCP client (Claude Desktop, Cursor, Windsurf) can query the catalog.

### 🔧 Tools exposed

| Tool | What it does |
|------|-------------|
| `list_voices` | List all voices, filter by language / mood / tag / duration |
| `search_voices` | Search by keyword **or spoken phrase** (e.g. `"ammi bacha le"`) |
| `get_voice` | Get full metadata + download URL for one voice by ID |
| `download_voice` | Get the direct download URL (agent fetches the bytes) |
| `random_voice` | Get a random voice, optionally filtered by language |

### 🔌 Configure your MCP client

**Claude Desktop** (`claude_desktop_config.json`):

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

**Cursor / Windsurf:** Add the same server under Settings → Model Context Protocol → Add server.

### 💬 Example agent prompts

> "Find a funny Tamil mass voice under 5 seconds."

```json
{ "language": "tamil", "mood": ["mass", "comic"], "max_duration_seconds": 5 }
```

> "Find the voice that says 'ammi bacha le'."

```json
{ "keyword": "ammi bacha le" }
```

> "Download the hero entry voice."

```json
{ "id": "hindi-hero-entry-001" }
```

---

## 🔍 Search by spoken phrase

Every voice carries `search_phrases` — the actual words spoken, so agents can match what a user types.

| User types | Matches |
|------------|---------|
| `"ammi bacha le"` (Hinglish) | Hindi clips tagged with that phrase |
| `"अम्मी बचा ले"` (Devanagari) | Same clips |
| `"mother save me"` (English) | Same clips |
| `"comic meme sound"` | Trending meme sounds |

Each phrase includes `text`, `script` (devanagari / hinglish / english / regional), and `meaning` (English translation).

---

## 🚀 Quick start

### 1. Clone the repo

```bash
git clone https://github.com/Zotixxx/medio.git
cd medio
```

### 2. Add a new voice

Place your audio file in `audios/<language>/`, then add a catalog entry:

```json
{
  "id": "hindi-my-clip-001",
  "title": "My Clip",
  "language": "hindi",
  "mood": ["comic"],
  "search_phrases": [
    { "text": "अम्मी बचा ले", "script": "devanagari", "meaning": "Ammi, save me" },
    { "text": "ammi bacha le", "script": "hinglish", "meaning": "Ammi, save me" }
  ],
  "tags": ["hindi", "meme", "funny"],
  "license": "fair-use",
  "source_url": "https://youtu.be/..."
}
```

### 3. Validate before committing

```bash
python scripts/validate_catalog.py
```

### 4. Run the MCP server

```bash
cd mcp-server
npm install
node server.js
```

---

## 🤝 How to contribute (humans & AI agents)

Every submission needs **both**:

1. 🎵 **Audio file** — short clip (under ~10s) in `audios/<language>/`
2. 📝 **Catalog entry** — in `catalog.json` with at least one `search_phrase`

### For AI agents (recommended)

Use the provided CLI to submit programmatically:

```bash
python scripts/add_voice.py \
  --audio audios/hindi/my-clip.mp3 \
  --id hindi-my-clip-001 \
  --title "My Clip" \
  --language hindi \
  --mood comic \
  --source_url "https://youtu.be/VIDEO_ID" \
  --search_phrase "अम्मी बचा ले || devanagari || Ammi, save me" \
  --search_phrase "ammi bacha le || hinglish || Ammi, save me" \
  --tags hindi,meme,funny \
  --license fair-use \
  --contributor @yourhandle
```

Then run `python scripts/validate_catalog.py` and open a Pull Request.

### Or open a GitHub Issue

Use the [voice submission template](.github/ISSUE_TEMPLATE/voice-submission.yml) and attach your audio file.

---

## 📢 Promotion plan (low effort)

Since you have other projects, promote in bursts:

| Phase | When | Action |
|-------|------|--------|
| 🌱 **Seed** | Week 1 | Add 30–50 voices; record a 2-min demo of an agent inserting a meme voice into a timeline |
| 🗣️ **Community** | Weeks 2–4 | Share in Indian creator Discords, WhatsApp/Telegram meme groups, r/IndianMemes; ask meme pages to shout out |
| 🤖 **Agent ecosystem** | Month 2 | Publish MCP server to npm/GitHub; write a "5-minute AI video editor with meme voices" tutorial |
| 📈 **Scale** | Ongoing | "Voice of the week" highlight; submit to MCP server directories (glama, mcp.so) |

Use hashtags: **#IndianMemeVoices #AIVideo #MCP**

---

## ⚖️ Legal / copyright

- Keep clips **under ~10 seconds**. No full songs, no full movie dialogues.
- Always **attribute the source** (`source` + `source_url`).
- Every entry needs a `license` field: `fair-use`, `creative-commons`, `public-domain`, or `other`.
- Contributors are responsible for the rights to what they submit.

---

## 🛠️ Tech stack

- **Catalog:** `catalog.json` (machine-readable, versioned)
- **MCP server:** Node.js, stdio-based
- **Audio:** MP3, 44.1 kHz, organized by language
- **Validation:** Python (`scripts/validate_catalog.py`)
- **Contribution CLI:** Python (`scripts/add_voice.py`)

---

<div align="center">

**Built with ❤️ for the Indian creator and AI agent community**

[★ Star this repo](https://github.com/Zotixxx/medio/stargazers) · [🍴 Fork it](https://github.com/Zotixxx/medio/fork) · [🐛 Report an issue](https://github.com/Zotixxx/medio/issues)

</div>
