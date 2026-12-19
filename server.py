#!/usr/bin/env python3
"""ThumbTitle MCP Server - Japanese title & thumbnail-text tools for note/blog writers.
Stdlib only. Transports: stdio (default) and Streamable HTTP (--http PORT, POST /mcp).
Metering: first FREE_CALLS calls per user id are free; beyond that tools return a
paywall message with a checkout link (mcp-monetize freeTierCalls/checkoutUrl pattern,
reimplemented from its public spec).
Env: THUMBTITLE_FREE_CALLS, THUMBTITLE_CHECKOUT_URL, THUMBTITLE_PRICE_LABEL,
     THUMBTITLE_STORE, THUMBTITLE_USER
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

FREE_CALLS = int(os.environ.get("THUMBTITLE_FREE_CALLS", "5"))
CHECKOUT_URL = os.environ.get("THUMBTITLE_CHECKOUT_URL", "https://starwing2.gumroad.com/l/oawnps")
PRICE_LABEL = os.environ.get("THUMBTITLE_PRICE_LABEL", "JPY 1,480 one-time (web edition)")
STORE_PATH = os.environ.get("THUMBTITLE_STORE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "usage.json"))
PROTOCOL_VERSION = "2024-11-05"


def _load_store():
    try:
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_store(store):
    try:
        tmp = STORE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(store, f, ensure_ascii=False)
        os.replace(tmp, STORE_PATH)
    except Exception:
        pass  # read-only container FS must not break tool calls


def charge(user_id):
    if FREE_CALLS < 0:
        return True, 0  # metering off: platform (e.g. MCPize) handles billing
    store = _load_store()
    used = int(store.get(user_id, 0)) + 1
    store[user_id] = used
    _save_store(store)
    return used <= FREE_CALLS, used


def paywall_text(tool_name, user_id, used):
    return (
        "Usage Limit Reached for `" + tool_name + "`\n\n"
        "Your " + str(FREE_CALLS) + " free calls are used up (" + str(used) + " calls).\n\n"
        "### Unlock: " + PRICE_LABEL + "\n"
        "Checkout: " + CHECKOUT_URL + "\n\n"
        "*User Ref: `" + user_id + "`*"
    )


# Japanese patterns are kept in unicode escapes to avoid encoding issues in transit.
PATTERNS_JA = [
    ("実績型", "{kw}で変わったこと｜数字で見るビフォーアフター"),
    ("実績型", "{kw}を続けて分かった、たった1つのこと"),
    ("失敗・正直型", "{kw}で失敗した話｜同じ間違いをしないために"),
    ("失敗・正直型", "正直に書く。{kw}はここがしんどかった"),
    ("手順型", "{kw}の始め方｜ゼロから分かる全手順"),
    ("手順型", "保存版：{kw}チェックリスト"),
    ("比較型", "{kw}、結局どれがいい？比べて分かった違い"),
    ("比較型", "{kw}の選び方｜迷ったらこの基準"),
    ("疑問型", "なぜ{kw}はうまくいかないのか"),
    ("疑問型", "{kw}って本当に必要？改めて考えた"),
    ("数字型", "{kw}で使った{num}つの道具と、その理由"),
    ("数字型", "{kw}の{num}つのコツ｜今日からできること"),
]


def tool_generate_titles(args):
    kw = str(args.get("keyword", "")).strip()
    if not kw:
        raise ValueError("keyword is required")
    num = str(args.get("number", "3"))
    genre = str(args.get("genre", "")).strip()
    out = []
    for kind, tpl in PATTERNS_JA:
        title = tpl.format(kw=kw, num=num)
        if genre:
            title = "【" + genre + "】" + title
        out.append({"pattern": kind, "title": title, "chars": len(title)})
    return {"keyword": kw, "count": len(out), "candidates": out}


def tool_check_thumbnail_text(args):
    main = str(args.get("main_text", ""))
    sub = str(args.get("sub_text", ""))
    total = len(main) + len(sub)
    lines = max(1, -(-len(main) // 12)) if main else 0
    score = 100
    if len(main) > 24:
        score -= (len(main) - 24) * 2
    if lines > 3:
        score -= (lines - 3) * 15
    if total == 0:
        score = 0
    score = max(0, min(100, score))
    advice = []
    if len(main) > 24:
        advice.append("メイン文は24字以内に短くすると一覧で読めます")
    if lines > 3:
        advice.append("メイン文は3行以内に収めると安全です")
    if not sub:
        advice.append("サブ文で具体性（数字・対象）を足すとクリック率が上がります")
    if not advice:
        advice.append("この長さならスマホの一覧でも読めます")
    return {"main_chars": len(main), "sub_chars": len(sub), "total_chars": total,
            "estimated_lines": lines, "readability_score": score, "advice": advice}


def tool_suggest_thumbnail_text(args):
    title = str(args.get("article_title", "")).strip()
    if not title:
        raise ValueError("article_title is required")
    main = title[:18]
    subs = ["初心者でもできる、今日からの手順", "数字と実例で分かりやすく解説", "失敗しないためのポイントまとめ"]
    return {"main_text": main, "sub_text_candidates": subs}


TOOLS = {
    "generate_titles": {
        "description": "Generate Japanese article title candidates in 6 proven patterns (results/failure/how-to/comparison/question/numbers) from a keyword.",
        "inputSchema": {"type": "object", "properties": {
            "keyword": {"type": "string", "description": "Main keyword or topic"},
            "genre": {"type": "string", "description": "Optional genre label prepended to titles"},
            "number": {"type": "string", "description": "Number used in number-pattern titles (default 3)"}},
            "required": ["keyword"]},
        "handler": tool_generate_titles,
    },
    "check_thumbnail_text": {
        "description": "Check Japanese thumbnail text length, estimated lines and small-list readability score for a 1280x670 note thumbnail.",
        "inputSchema": {"type": "object", "properties": {
            "main_text": {"type": "string"}, "sub_text": {"type": "string"}}, "required": ["main_text"]},
        "handler": tool_check_thumbnail_text,
    },
    "suggest_thumbnail_text": {
        "description": "Suggest a short main thumbnail text (<=18 chars) plus sub-text candidates from an article title.",
        "inputSchema": {"type": "object", "properties": {"article_title": {"type": "string"}}, "required": ["article_title"]},
        "handler": tool_suggest_thumbnail_text,
    },
}


def handle_rpc(req, user_id):
    method = req.get("method", "")
    rid = req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "thumbtitle-mcp", "version": "0.1.0"}}}
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": [
            {"name": n, "description": t["description"], "inputSchema": t["inputSchema"]}
            for n, t in TOOLS.items()]}}
    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name", "")
        args = params.get("arguments", {}) or {}
        tool = TOOLS.get(name)
        if not tool:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "unknown tool: " + name}}
        allowed, used = charge(user_id)
        if not allowed:
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text", "text": paywall_text(name, user_id, used)}], "isError": True}}
        try:
            data = tool["handler"](args)
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text", "text": "Error: " + str(e)}], "isError": True}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found: " + method}}


def serve_stdio():
    user_id = os.environ.get("THUMBTITLE_USER", "local-user")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        resp = handle_rpc(req, user_id)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def serve_http(port):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            # health check endpoint for hosting platforms
            payload = b'{"status":"ok","server":"thumbtitle-mcp"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_POST(self):
            if self.path.rstrip("/") not in ("/mcp", ""):
                self.send_response(404)
                self.end_headers()
                return
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length) if length else b"{}"
            user_id = self.headers.get("X-User-Id", "http-user")
            try:
                req = json.loads(body.decode("utf-8"))
            except Exception:
                self.send_response(400)
                self.end_headers()
                return
            resp = handle_rpc(req, user_id)
            payload = json.dumps(resp, ensure_ascii=False).encode("utf-8") if resp else b""
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if payload:
                self.wfile.write(payload)

        def log_message(self, *a):
            pass

    HTTPServer(("0.0.0.0", port), H).serve_forever()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--http":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else int(os.environ.get("PORT", "8080"))
        serve_http(port)
    else:
        serve_stdio()
