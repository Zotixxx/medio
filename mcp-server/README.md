# Medio MCP Server

Model Context Protocol server for the Indian meme-voice catalog. Exposes tools so AI video-editing agents (Claude Desktop, Cursor, Windsurf, etc.) can search and download voices.

## Tools exposed

| Tool | Description |
|------|-------------|
| `list_voices` | List all voices, optionally filtered by language/mood/tag |
| `search_voices` | Full-text search over title, tags, language, mood |
| `get_voice` | Get full metadata + download URL for one voice by ID |
| `download_voice` | Returns the raw download URL (agent fetches it) |
| `random_voice` | Get a random voice, optionally filtered by language |

## Install & run

```bash
cd mcp-server
npm install
node server.js
```

The server communicates over stdio (standard MCP). Point your MCP client at it:

### Claude Desktop (`claude_desktop_config.json`)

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

### Cursor / Windsurf

Add the same server config under Settings → Model Context Protocol → Add server.

## Example agent prompts

> "Find a funny Tamil mass voice under 5 seconds."
> ```
> → search_voices({ language: "tamil", mood: ["mass","comic"], max_duration_seconds: 5 })
> ```

> "Download the hero entry voice."
> ```
> → get_voice({ id: "hindi-hero-entry-001" })
> → download_voice({ id: "hindi-hero-entry-001" })
> ```

## Developing

The server reads `../catalog.json` at startup. Add voices to the catalog, restart the server, and they're immediately available to agents.
