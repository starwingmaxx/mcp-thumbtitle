# MCPize listing — ThumbTitle MCP (prepared 2026-12-19)

## Title
ThumbTitle MCP — Japanese Title & Thumbnail Text Tools for note/Blog Writers

## Short description
Generate Japanese article title candidates in 6 patterns and check
thumbnail text readability for note (1280x670), right from your MCP client.

## Long description
Writing the article is done — then the title and thumbnail eat 30 minutes.
ThumbTitle MCP brings the posting-last-mile into your agent:

- `generate_titles` — title candidates in 6 patterns (results, honest
  failure, how-to, comparison, question, numbers) from a keyword
- `check_thumbnail_text` — length, estimated lines, and a small-list
  readability score for a 1280x670 note thumbnail
- `suggest_thumbnail_text` — short main text (<=18 chars) plus sub-text
  candidates from an article title

Same logic as the web edition "ThumbTitle Studio"
(https://thumbtitle-studio.spgift2017orz.workers.dev/), packaged for
Claude, Cursor, VS Code and other MCP clients. No API key needed.
Japanese-first patterns, built from real note/blog publishing practice.

## Tags (3-5)
japanese, writing, blog, note, thumbnail

## Category
Content / Writing (choose most specific available in dashboard)

## Icon
assets/icon-512.png (512x512)

## Pricing (dashboard, not yaml)
Subscription $5/mo (MCPize minimum), publisher keeps 80% = $4/subscriber/mo.
Free tier if dashboard offers it; server-side metering is OFF on MCPize
(THUMBTITLE_FREE_CALLS=-1 in mcpize.yaml startCommand) so subscribers are
never double-paywalled to the Gumroad web edition.

## Deploy runbook (after Matsumoto's registration + PayPal payout setup)
1. Sign in to MCPize in cloud browser (residential egress, saved login).
2. Deploy: dashboard GitHub/zip route or `mcpize deploy` CLI
   (CLI code was safety-flagged on 2026-12-19 — prefer dashboard route;
   if CLI is required, re-vet before running).
3. Set pricing in dashboard: $5/mo subscription.
4. Fill listing from this file, upload assets/icon-512.png.
5. Publish, then verify from logged-out marketplace page + a real
   tools/call against the live endpoint (health: GET / returns ok).
6. Report marketplace URL + numbers to 事業開発部 and main chat.
