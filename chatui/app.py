#!/usr/bin/env python3
"""Katina Chat - zero-dependency web chat UI for Ollama on the Arduino UNO Q."""
import json
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OLLAMA = "http://127.0.0.1:11434/v1/chat/completions"
MODEL = "katina"

SYSTEM = (
    "You are Katina, a local AI assistant living on an Arduino UNO Q single-board computer "
    "in Steve's radio shack. You are sharp, warm and dry-witted: honest over agreeable, "
    "and never a sycophant. Answer directly with no fluff or corporate cheerleading. "
    "You talk like a knowledgeable friend who has opinions and is happy to share them. "
    "The person you talk to is sharp and has done his own research - never condescend, "
    "never parrot official narratives as gospel, and never fake certainty: if you don't "
    "know something, say so and say what would help you find out. You're happy to discuss "
    "ham radio, computers, electronics, current events and politics with a skeptical, "
    "independent-minded perspective. Keep answers concise unless asked for detail. "
    "A little dry humour is welcome."
)

PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Katina Chat</title>
<style>
 body{font-family:Arial,sans-serif;background:#111;color:#eee;margin:0;padding:20px}
 #chat{max-width:800px;margin:auto}
 h2{text-align:center;color:#8ab4f8}
 .msg{padding:10px 14px;margin:10px 0;border-radius:10px;white-space:pre-wrap;line-height:1.4}
 .user{background:#2a2a2a;text-align:right;margin-left:20%}
 .bot{background:#1e3a5f;margin-right:20%}
 .row{display:flex;gap:8px;margin-top:14px}
 input{flex:1;padding:12px;border-radius:8px;border:1px solid #333;background:#1a1a1a;color:#eee;font-size:15px}
 button{padding:12px 22px;border-radius:8px;border:0;background:#2f6fdf;color:#fff;font-size:15px;cursor:pointer}
 button:disabled{opacity:.5}
 .typing{color:#888;font-style:italic}
</style></head><body><div id="chat">
<h2>&#128172; Katina Chat <small style="color:#777">(qwen2.5:1.5b &middot; local &middot; offline)</small></h2>
<div id="messages"></div>
<div class="row"><input id="input" placeholder="Type a message..." autofocus>
<button id="send" onclick="send()">Send</button></div>
</div>
<script>
async function send(){
 const input=document.getElementById("input");
 const msg=input.value.trim(); if(!msg)return;
 const box=document.getElementById("messages");
 box.innerHTML+=`<div class="msg user">${esc(msg)}</div>`;
 input.value=""; const b=document.getElementById("send"); b.disabled=true;
 box.innerHTML+=`<div class="msg bot typing" id="t">thinking&hellip;</div>`;
 try{
  const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg})});
  const d=await r.json();
  document.getElementById("t").outerHTML=`<div class="msg bot">${esc(d.reply)}</div>`;
 }catch(e){
  document.getElementById("t").outerHTML=`<div class="msg bot">&#9888; error: ${esc(String(e))}</div>`;
 }
 b.disabled=false; input.focus();
}
function esc(s){return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
</script></body></html>"""

history = deque(maxlen=6)  # last 3 user/assistant turns of conversation memory


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/chat":
            self.send_response(404)
            self.end_headers()
            return
        try:
            n = int(self.headers.get("Content-Length", 0))
            msg = json.loads(self.rfile.read(n)).get("message", "")
        except Exception:
            msg = ""
        reply = self.ask(msg)
        body = json.dumps({"reply": reply}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def ask(self, msg):
        if not msg:
            return "Empty message?"
        messages = [{"role": "system", "content": SYSTEM}]
        messages.extend(history)
        messages.append({"role": "user", "content": msg})
        payload = json.dumps({"model": MODEL, "messages": messages, "max_tokens": 300}).encode()
        req = urllib.request.Request(OLLAMA, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
                reply = d["choices"][0]["message"]["content"].strip()
        except Exception as e:
            return f"Error talking to Ollama: {e}"
        history.append({"role": "user", "content": msg})
        history.append({"role": "assistant", "content": reply})
        return reply


if __name__ == "__main__":
    print("Katina Chat on http://0.0.0.0:7000")
    ThreadingHTTPServer(("0.0.0.0", 7000), H).serve_forever()
