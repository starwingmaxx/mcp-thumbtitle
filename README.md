# ThumbTitle MCP Server

Japanese title & thumbnail-text tools for note / blog writers, as an MCP server
for Claude, Cursor, VS Code and other MCP clients.

## Tools
- `generate_titles` — title candidates in 6 patterns (results / honest-failure /
  how-to / comparison / question / numbers) from a keyword
- `check_thumbnail_text` — length, estimated lines and readability score for a
  1280x670 note thumbnail
- `suggest_thumbnail_text` — short main text (<=18 chars) + sub-text candidates
  from an article title

Same logic as the web edition "ThumbTitle Studio"
(https://thumbtitle-studio.spgift2017orz.workers.dev/), packaged for agent use.

## Run locally (stdio)
```bash
python3 server.py
```
No dependencies (Python 3.10+ stdlib only).

Claude Desktop / Cursor config:
```json
{ "mcpServers": { "thumbtitle": { "command": "python3", "args": ["/path/to/server.py"] } } }
```

## HTTP (for MCPize Cloud)
```bash
python3 server.py --http 8080   # POST /mcp, user id via X-User-Id header
```

## Pricing model
- Free: 5 tool calls per user (metered locally, JSON store)
- Beyond the free tier, tools return a paywall message with a checkout link
  (`THUMBTITLE_CHECKOUT_URL`, default: the web edition on Gumroad, JPY 1,480 one-time)
- On MCPize: subscription from $5/mo (platform minimum), publisher keeps 80%

## Tests
```bash
python3 test_client.py   # initialize / tools-list / 5 free calls / paywall on 6th+
```
