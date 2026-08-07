#!/usr/bin/env python3
"""
LLM Router v1 — Free Model Proxy (Zero dependencies)
Chạy: python3 router.py
Test: curl http://localhost:8080/v1/chat/completions -d '{"model":"gemini-2.5-flash","messages":[{"role":"user","content":"Xin chào"}]}'
"""

import os, json, http.server, urllib.request, urllib.error, sys

PORT = int(os.getenv("PORT", "8080"))

# ── Free Models ──
MODELS = {
    "gemini-2.5-flash": {
        "provider": "gemini", "env_key": "GEMINI_API_KEY",
        "base": "https://generativelanguage.googleapis.com/v1beta/openai",
        "note": "Google Gemini 2.5 Flash — Free 60rpm"
    },
    "gemini-2.0-flash": {
        "provider": "gemini", "env_key": "GEMINI_API_KEY",
        "base": "https://generativelanguage.googleapis.com/v1beta/openai",
        "note": "Google Gemini 2.0 Flash — Free"
    },
    "llama-3.3-70b": {
        "provider": "groq", "env_key": "GROQ_API_KEY",
        "base": "https://api.groq.com/openai/v1",
        "note": "Groq Llama 3.3 70B — Free 30rpm"
    },
    "mixtral-8x7b": {
        "provider": "groq", "env_key": "GROQ_API_KEY",
        "base": "https://api.groq.com/openai/v1",
        "note": "Groq Mixtral 8x7B — Free"
    },
    "llama-3.1-8b": {
        "provider": "groq", "env_key": "GROQ_API_KEY",
        "base": "https://api.groq.com/openai/v1",
        "note": "Groq Llama 3.1 8B — Free, siêu nhanh"
    },
    "deepseek-chat": {
        "provider": "deepseek", "env_key": "DEEPSEEK_API_KEY",
        "base": "https://api.deepseek.com/v1",
        "note": "DeepSeek V3 — $0.14/M tokens"
    },
}

def find_best_model(wanted=None):
    if wanted and wanted in MODELS:
        info = MODELS[wanted]
        if os.getenv(info["env_key"]):
            return wanted, info
    for mid, info in MODELS.items():
        if os.getenv(info["env_key"]):
            return mid, info
    return None, None

def call_provider(model_id, info, body):
    key = os.getenv(info["env_key"])
    base = info["base"].rstrip("/")
    body["model"] = model_id
    data = json.dumps(body).encode()
    url = f"{base}/chat/completions"
    headers = {"Content-Type": "application/json"}
    if info["provider"] == "gemini":
        url = f"{base}/chat/completions?key={key}"
    else:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 429: raise RateLimitError(f"{model_id}: rate limited")
        raise ProviderError(f"{model_id}: HTTP {e.code} — {e.read().decode()[:200]}")
    except Exception as e:
        raise ProviderError(f"{model_id}: {str(e)[:200]}")

class RateLimitError(Exception): pass
class ProviderError(Exception): pass

class RouterHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        sys.stderr.write(f"[LLM-Router] {args[0]} {args[1]} {args[2]}\n")
    def _send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length)) if length > 0 else {}
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()
    def do_GET(self):
        if self.path == "/v1/models":
            models = [{"id": mid, "object": "model", "owned_by": info["provider"], "note": info["note"]} for mid, info in MODELS.items()]
            self._send_json({"object": "list", "data": models})
        elif self.path == "/health":
            keys = {info["provider"]: ("✅" if os.getenv(info["env_key"]) else "❌") for info in MODELS.values()}
            self._send_json({"status": "ok", "api_keys": keys, "models": len(MODELS)})
        else:
            self._send_json({"error": "Not found"}, 404)
    def do_POST(self):
        if self.path != "/v1/chat/completions":
            return self._send_json({"error": "Not found"}, 404)
        try:
            body = self._read_body()
        except Exception as e:
            return self._send_json({"error": f"Invalid JSON: {e}"}, 400)
        wanted = body.get("model", "")
        mid, info = find_best_model(wanted)
        if mid:
            try:
                return self._send_json(call_provider(mid, info, body))
            except (RateLimitError, ProviderError) as e:
                sys.stderr.write(f"⚠️ {mid}: {e}\n")
        for mid, info in MODELS.items():
            if not os.getenv(info["env_key"]): continue
            try:
                result = call_provider(mid, info, body)
                sys.stderr.write(f"✅ Fallback → {mid}\n")
                return self._send_json(result)
            except (RateLimitError, ProviderError) as e:
                sys.stderr.write(f"⚠️ {mid}: {e}\n")
        self._send_json({"error": "All providers exhausted"}, 503)

def main():
    print(f"🚀 LLM Router — Free Model Proxy on :{PORT}")
    print("   Models:")
    for mid, info in MODELS.items():
        k = "✅" if os.getenv(info["env_key"]) else "❌"
        print(f"   {k} {mid:25s} — {info['note']}")
    http.server.HTTPServer(("0.0.0.0", PORT), RouterHandler).serve_forever()

if __name__ == "__main__":
    main()
