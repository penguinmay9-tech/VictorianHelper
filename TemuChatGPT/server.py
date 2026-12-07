from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from pathlib import Path
from collections import defaultdict, deque
from threading import Lock
import json, os, time

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "8000"))
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
RATE_LIMIT, RATE_WINDOW = 10, 60
requests_by_ip = defaultdict(deque)
rate_lock = Lock()
SYSTEM_PROMPT = ("You are TemuChatGPT, a helpful, friendly assistant. "
                 "Be clear and age-appropriate. Do not claim to be human. "
                 "If you are unsure, say so.")

def allowed(ip):
    now = time.time()
    with rate_lock:
        bucket = requests_by_ip[ip]
        while bucket and now - bucket[0] > RATE_WINDOW:
            bucket.popleft()
        if len(bucket) >= RATE_LIMIT:
            return False
        bucket.append(now)
        return True

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"ok": True, "mode": "cloud" if GROQ_API_KEY else "local"})
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return
        if not allowed(self.client_address[0]):
            self.send_json(429, {"error": "Too many messages. Please wait a minute and try again."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > 50000:
                self.send_json(413, {"error": "Message is too large."})
                return
            data = json.loads(self.rfile.read(size))
            incoming = data.get("messages", [])
            if not isinstance(incoming, list) or not incoming:
                self.send_json(400, {"error": "Please send a message."})
                return
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for item in incoming[-20:]:
                if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
                    continue
                content = item.get("content", "")
                if not isinstance(content, str) or len(content) > 6000:
                    self.send_json(400, {"error": "A message is too long."})
                    return
                messages.append({"role": item["role"], "content": content})
            if len(messages) < 2 or messages[-1]["role"] != "user":
                self.send_json(400, {"error": "Please send a user message."})
                return

            if GROQ_API_KEY:
                payload = json.dumps({"model": GROQ_MODEL, "messages": messages, "max_tokens": 1200}).encode()
                req = Request("https://api.groq.com/openai/v1/chat/completions", data=payload,
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + GROQ_API_KEY})
                with urlopen(req, timeout=90) as response:
                    result = json.loads(response.read().decode())
                answer = result["choices"][0]["message"]["content"]
            else:
                payload = json.dumps({"model": OLLAMA_MODEL, "messages": messages[1:], "stream": False}).encode()
                req = Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"})
                with urlopen(req, timeout=180) as response:
                    result = json.loads(response.read().decode())
                answer = result.get("message", {}).get("content", "")
            self.send_json(200, {"message": {"role": "assistant", "content": answer}})
        except HTTPError:
            self.send_json(502, {"error": "The AI service returned an error. Check server settings and usage limits."})
        except URLError:
            self.send_json(503, {"error": "Could not reach the AI service. Please try again shortly."})
        except (KeyError, ValueError, TypeError, json.JSONDecodeError):
            self.send_json(500, {"error": "The server could not process that response."})
        except Exception:
            self.send_json(500, {"error": "Something went wrong on the server."})

if __name__ == "__main__":
    mode = "Groq cloud AI" if GROQ_API_KEY else "local Ollama AI"
    print(f"TemuChatGPT starting in {mode} mode on port {PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
