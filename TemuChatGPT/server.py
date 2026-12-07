from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
OLLAMA = "http://127.0.0.1:11434/api/chat"

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404); return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(size))
            payload = json.dumps({"model":"llama3.2:3b","messages":data.get("messages", [])[-30:],"stream":False}).encode()
            req = Request(OLLAMA, data=payload, headers={"Content-Type":"application/json"})
            with urlopen(req, timeout=300) as res:
                result = json.loads(res.read().decode())
            out = json.dumps({"message":result.get("message",{})}).encode()
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(out))); self.end_headers(); self.wfile.write(out)
        except URLError:
            self.send_error(503,"Cannot reach Ollama. Check that Ollama is running.")
        except Exception as exc:
            self.send_error(500,str(exc))

if __name__ == "__main__":
    print("TemuChatGPT: open http://localhost:8000")
    print("Keep this window open. Press Ctrl+C to stop.")
    ThreadingHTTPServer(("127.0.0.1",8000),Handler).serve_forever()
