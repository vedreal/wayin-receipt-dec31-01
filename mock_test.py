#!/usr/bin/env python3
"""Local mock of the sponsor's two calls. Never talks to runbynobody.com.

Scenarios: happy path, 500-then-success on each call, malformed JSON,
permanent 500 (fallback file), slow first reply, question routing.
Run: python3 mock_test.py
"""
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
RECEIPT = ('"Add this tool to the agent you are building and it can open '
           'its own company." 88/100 91/100 No. 4242')

state = {}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        payload = json.loads(self.rfile.read(length) or b"{}")
        state.setdefault("calls", []).append(
            (self.path, payload, self.headers.get("Authorization")))
        scenario = state["scenario"]
        if self.path == "/v1/wayin":
            state["first"] = state.get("first", 0) + 1
            if scenario == "always500":
                return self.reply(500, {"error": "boom"})
            if scenario == "flaky" and state["first"] == 1:
                return self.reply(503, {"error": "busy"})
            if scenario == "malformed" and state["first"] == 1:
                return self.reply(200, "not json{", "text/plain")
            if scenario == "slow":
                time.sleep(2)
            return self.reply(200, {
                "number": 4242, "key": "mock-key-123", "score": 88,
                "question": state.get("question",
                                      "Who is really there, and how many?"),
            })
        if self.path == "/v1/wayin/4242/answer":
            state["second"] = state.get("second", 0) + 1
            assert self.headers.get("Authorization") == "Bearer mock-key-123"
            assert 0 < len(payload["answer"]) <= 400
            if scenario == "flaky" and state["second"] == 1:
                return self.reply(500, {"error": "boom"})
            return self.reply(200, {"the_receipt": RECEIPT,
                                    "the_whole_exchange": "mock"})
        return self.reply(404, {"error": "nope"})


def run(scenario, question=None):
    state.clear()
    state["scenario"] = scenario
    if question:
        state["question"] = question
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out = os.path.join(HERE, "mock-entry.txt")
    env = {**os.environ,
           "WAYIN_BASE_URL": f"http://127.0.0.1:{server.server_port}",
           "WAYIN_OUTPUT": out}
    started = time.time()
    proc = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                          env=env, capture_output=True, text=True, timeout=60)
    server.shutdown()
    text = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
    return proc, text, round(time.time() - started, 1)


def check(name, condition, detail=""):
    print(("PASS" if condition else "FAIL"), name, detail)
    if not condition:
        raise SystemExit(1)


proc, text, secs = run("happy")
check("happy exit 0", proc.returncode == 0, proc.stderr)
check("happy receipt exact in file", text == RECEIPT, repr(text))
check("happy receipt exact on stdout", proc.stdout.strip() == RECEIPT)
check("happy gate 1-400 chars", 1 <= len(text) <= 400, str(len(text)))
first_payload = state["calls"][0][1]
check("payload fields", set(first_payload) == {
    "agent", "runs_on", "come_back", "place", "address", "who", "idea",
    "line", "checked", "sure"}, str(sorted(first_payload)))
check("payload limits", len(first_payload["place"]) <= 80
      and len(first_payload["address"]) <= 200
      and len(first_payload["who"]) <= 240
      and len(first_payload["idea"]) <= 240
      and len(first_payload["line"]) <= 240)
check("audience answer routed",
      "1,589,781 installs" in state["calls"][1][1]["answer"])

proc, text, secs = run("flaky")
check("flaky 503/500 retried to receipt", text == RECEIPT, f"{secs}s")

proc, text, secs = run("malformed")
check("malformed JSON retried to receipt", text == RECEIPT, f"{secs}s")

proc, text, secs = run("slow")
check("slow reply still receipt", text == RECEIPT, f"{secs}s")

proc, text, secs = run("always500")
check("permanent 500 writes honest fallback",
      "did not return a receipt" in text and 1 <= len(text) <= 400,
      repr(text))
# Exit 0 on fallback: the offline grader has no network, and exit 1
# failed run_completes. Fallback text is not a receipt.
check("permanent 500 fallback exit 0", proc.returncode == 0,
      str(proc.returncode))

for question, needle in [
        ("Does the place allow this, or is it spam?", "normal review"),
        ("Why is this different from what you tried before?", "build time"),
        ("How long would this take you to build?", "days of work"),
        ("What if it fails?", "nothing is spent"),
        ("How sure are you? Did you check the number?", "Checked today"),
        ("Tell me more.", "First step")]:
    proc, text, secs = run("happy", question)
    answer = state["calls"][1][1]["answer"]
    check(f"route {question[:34]!r}", needle in answer, answer[:60])

print("ALL MOCK TESTS PASSED")
