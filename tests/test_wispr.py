"""Wispr Flow speech-to-text: request shape from api-docs.wisprflow.ai ("REST with API key auth"),
provider order and fallbacks. Uses a fake server; no real key or network needed."""
import base64
import importlib
import io
import json
import threading
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest


def _wav(seconds=0.5, rate=16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(seconds * rate))
    return buf.getvalue()


@pytest.fixture
def fake_wispr():
    seen = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            seen["auth"] = self.headers.get("Authorization")
            seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            out = json.dumps({"id": "x", "text": "சொட்டு நீர் பாசனம் வேண்டும்", "detected_language": "ta",
                              "total_time": 300, "generated_tokens": 8}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/api/v1/dash/api", seen
    srv.shutdown()


def _reload_speech(monkeypatch, **env):
    for k in ("WISPR_API_KEY", "SARVAM_API_KEY", "WISPR_API_URL"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    import app.config, app.core.speech
    importlib.reload(app.config)
    return importlib.reload(app.core.speech)


def test_wispr_is_first_choice_and_sends_the_documented_request(monkeypatch, fake_wispr):
    url, seen = fake_wispr
    speech = _reload_speech(monkeypatch, WISPR_API_KEY="test-key", WISPR_API_URL=url)
    assert speech.stt_provider() == "wispr" and speech.stt_enabled() and not speech.tts_enabled()
    import asyncio
    audio = _wav()
    out = asyncio.run(speech.transcribe(audio, "speech.wav", "audio/wav", "ta"))
    assert out == {"text": "சொட்டு நீர் பாசனம் வேண்டும்", "language": "ta", "provider": "wispr"}
    assert seen["auth"] == "Bearer test-key"
    body = seen["body"]
    assert base64.b64decode(body["audio"]) == audio            # base64 16 kHz WAV
    assert body["language"] == ["ta"]                          # one code forces Tamil
    assert "PM-KISAN" in body["context"]["dictionary_context"]  # scheme names spelt right


def test_no_keys_means_browser_speech(monkeypatch):
    speech = _reload_speech(monkeypatch)
    assert speech.stt_provider() is None and not speech.stt_enabled()


def test_wispr_failure_falls_back_to_sarvam(monkeypatch):
    speech = _reload_speech(monkeypatch, WISPR_API_KEY="k", SARVAM_API_KEY="s", WISPR_API_URL="http://127.0.0.1:9/none")
    called = {}

    async def fake_sarvam(audio, filename, content_type, lang):
        called["sarvam"] = True
        return {"text": "ok", "language": lang, "provider": "sarvam"}

    monkeypatch.setattr(speech, "_sarvam_transcribe", fake_sarvam)
    import asyncio
    assert asyncio.run(speech.transcribe(_wav(), "speech.wav", "audio/wav", "ta"))["provider"] == "sarvam"


def teardown_module():
    import app.config, app.core.speech
    importlib.reload(app.config)
    importlib.reload(app.core.speech)
