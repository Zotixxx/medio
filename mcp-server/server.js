#!/usr/bin/env node
/**
 * Medio MCP Server — stdio-based MCP server for the Indian meme-voice catalog.
 *
 * Exposes:
 *   list_voices, search_voices, get_voice, download_voice, random_voice
 *
 * Usage:
 *   node server.js
 *
 * Configure your MCP client (Claude Desktop, Cursor, Windsurf) to run this file
 * over stdio. It reads ../catalog.json relative to this file.
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '..');
const CATALOG_PATH = path.join(REPO_ROOT, 'catalog.json');

let catalog = null;

function loadCatalog() {
  const raw = fs.readFileSync(CATALOG_PATH, 'utf8');
  catalog = JSON.parse(raw);
  return catalog;
}

function voiceMatchesFilter(v, { language, mood, tag, max_duration_seconds, keyword }) {
  if (language && v.language !== language) return false;
  if (mood && !v.mood.some(m => mood.includes(m))) return false;
  if (tag && !v.tags.some(t => tag.toLowerCase().split(',').includes(t.toLowerCase()))) return false;
  if (max_duration_seconds !== undefined && v.duration_seconds > max_duration_seconds) return false;
  if (keyword) {
    const k = keyword.toLowerCase();
    const haystack = [v.id, v.title, v.language, ...v.mood, ...v.tags, v.source].join(' ').toLowerCase();
    if (!haystack.includes(k)) return false;
  }
  return true;
}

/* ---------- MCP protocol layer ---------- */

const messages = []; // incoming line buffer

function respond(obj) {
  process.stdout.write(JSON.stringify(obj) + '\n');
}

function errorResponse(id, code, message) {
  respond({ jsonrpc: '2.0', id, error: { code, message } });
}

function successResponse(id, result) {
  respond({ jsonrpc: '2.0', id, result });
}

function handleRequest(rawLine) {
  let req;
  try {
    req = JSON.parse(rawLine);
  } catch {
    return; // ignore malformed lines
  }

  const { id, method, params } = req;

  // Initialize
  if (method === 'initialize') {
    successResponse(id, {
      protocolVersion: '2024-11-05',
      capabilities: { tools: {} },
      serverInfo: { name: 'medio', version: '1.0.0' }
    });
    return;
  }

  if (method === 'initialized') {
    return; // notification, no response
  }

  // List available tools
  if (method === 'tools/list') {
    successResponse(id, {
      tools: [
        {
          name: 'list_voices',
          description: 'List catalog voices, optionally filtered by language/mood/tag/duration.',
          inputSchema: {
            type: 'object',
            properties: {
              language: { type: 'string', description: 'Filter by language (hindi, tamil, ...)' },
              mood: { type: 'array', items: { type: 'string' }, description: 'Filter by mood' },
              tag: { type: 'string', description: 'Filter by tag (comma-separated)' },
              max_duration_seconds: { type: 'number', description: 'Maximum duration in seconds' },
              limit: { type: 'number', description: 'Max results to return' }
            },
            additionalProperties: false
          }
        },
        {
          name: 'search_voices',
          description: 'Full-text search over title, tags, language, mood, source.',
          inputSchema: {
            type: 'object',
            properties: {
              keyword: { type: 'string', description: 'Search keyword' },
              language: { type: 'string' },
              mood: { type: 'array', items: { type: 'string' } },
              max_duration_seconds: { type: 'number' },
              limit: { type: 'number' }
            },
            additionalProperties: false
          }
        },
        {
          name: 'get_voice',
          description: 'Get full metadata + download URL for one voice by ID.',
          inputSchema: {
            type: 'object',
            properties: { id: { type: 'string' } },
            required: ['id'],
            additionalProperties: false
          }
        },
        {
          name: 'download_voice',
          description: 'Get the direct download URL for a voice (agent fetches the bytes).',
          inputSchema: {
            type: 'object',
            properties: { id: { type: 'string' } },
            required: ['id'],
            additionalProperties: false
          }
        },
        {
          name: 'random_voice',
          description: 'Get a random voice, optionally filtered by language.',
          inputSchema: {
            type: 'object',
            properties: { language: { type: 'string' } },
            additionalProperties: false
          }
        }
      ]
    });
    return;
  }

  // Call a tool
  if (method === 'tools/call') {
    if (!catalog) loadCatalog();
    const { name, arguments: args = {} } = params;

    try {
      let result;

      if (name === 'list_voices') {
        const matches = catalog.voices.filter(v =>
          voiceMatchesFilter(v, {
            language: args.language,
            mood: args.mood,
            tag: args.tag,
            max_duration_seconds: args.max_duration_seconds
          })
        );
        const limited = args.limit ? matches.slice(0, args.limit) : matches;
        result = { voices: limited, total: matches.length };
      } else if (name === 'search_voices') {
        const matches = catalog.voices.filter(v =>
          voiceMatchesFilter(v, {
            language: args.language,
            mood: args.mood,
            keyword: args.keyword,
            max_duration_seconds: args.max_duration_seconds
          })
        );
        const limited = args.limit ? matches.slice(0, args.limit) : matches;
        result = { voices: limited, total: matches.length, keyword: args.keyword };
      } else if (name === 'get_voice') {
        const v = catalog.voices.find(x => x.id === args.id);
        if (!v) throw new Error(`Voice not found: ${args.id}`);
        result = { voice: v };
      } else if (name === 'download_voice') {
        const v = catalog.voices.find(x => x.id === args.id);
        if (!v) throw new Error(`Voice not found: ${args.id}`);
        result = {
          id: v.id,
          title: v.title,
          download_url: v.download_url,
          file: v.file,
          format: v.format,
          duration_seconds: v.duration_seconds
        };
      } else if (name === 'random_voice') {
        const pool = catalog.voices.filter(v =>
          voiceMatchesFilter(v, { language: args.language })
        );
        if (pool.length === 0) throw new Error('No voices match the filter');
        const pick = pool[Math.floor(Math.random() * pool.length)];
        result = { voice: pick };
      } else {
        throw new Error(`Unknown tool: ${name}`);
      }

      successResponse(id, result);
    } catch (err) {
      errorResponse(id, -32603, err.message);
    }
    return;
  }

  // Unknown method
  errorResponse(id, -32601, `Method not found: ${method}`);
}

/* ---------- stdio loop ---------- */

process.stdin.setEncoding('utf8');
let buffer = '';

process.stdin.on('data', (chunk) => {
  buffer += chunk;
  let idx;
  while ((idx = buffer.indexOf('\n')) !== -1) {
    const line = buffer.slice(0, idx).trim();
    buffer = buffer.slice(idx + 1);
    if (line) handleRequest(line);
  }
});

process.stdin.on('end', () => {
  if (buffer.trim()) handleRequest(buffer.trim());
  process.exit(0);
});

// Load catalog eagerly to fail fast on bad JSON
try {
  loadCatalog();
  process.stderr.write('medio MCP server ready\n');
} catch (err) {
  process.stderr.write(`medio MCP server failed to load catalog: ${err.message}\n`);
  process.exit(1);
}
