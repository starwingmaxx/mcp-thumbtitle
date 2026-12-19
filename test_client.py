#!/usr/bin/env python3
"""Stdio test harness: initialize -> tools/list -> call generate_titles 7 times.
Expects calls 1-5 to succeed and calls 6-7 to return the paywall (free tier = 5).
Uses a temp usage store so reruns are deterministic."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    store = os.path.join(tempfile.mkdtemp(), "usage.json")
    env = dict(os.environ, THUMBTITLE_STORE=store, THUMBTITLE_USER="test-user")
    proc = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "server.py")],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env,
    )
    def rpc(obj):
        proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        proc.stdin.flush()
        if obj.get("id") is None:
            return None
        return json.loads(proc.stdout.readline())

    init = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init["result"]["serverInfo"]["name"] == "thumbtitle-mcp", init
    rpc({"jsonrpc": "2.0", "method": "notifications/initialized"})
    tools = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    names = [t["name"] for t in tools["result"]["tools"]]
    assert names == ["generate_titles", "check_thumbnail_text", "suggest_thumbnail_text"], names

    results = []
    for i in range(7):
        r = rpc({"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call",
                 "params": {"name": "generate_titles", "arguments": {"keyword": "note サムネイル", "number": "5"}}})
        text = r["result"]["content"][0]["text"]
        results.append(("paywall" if "Usage Limit Reached" in text else "ok"))
    proc.terminate()
    assert results == ["ok"] * 5 + ["paywall"] * 2, results
    print("PASS initialize/tools-list/5 free calls/2 paywall:", results)

if __name__ == "__main__":
    main()
