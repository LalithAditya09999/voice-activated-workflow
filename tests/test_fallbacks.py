"""Slow or failing AI services hand over quickly: the answer falls back to the offline assistant,
listening and speaking fall back to Bhashini. Fake services only: no keys or network."""
import asyncio
import base64
import importlib
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from app.core.actions import Actions, Session
from app.core.domains import load_registry
from app.core.sarvam_agent import SarvamAgent
from app.core.tracker import Tracker

ROOT = Path(__file__).resolve().parent.parent


# ---------------- the answer: a time limit, then offline ----------------
class SlowSarvam:
    """Takes `seconds` to answer; like the real client, gives up at the request's timeout."""
    def __init__(self, seconds):
        self.seconds, self.chat, self.timeouts = seconds, self, []

    def completions(self, **kw):
        limit = kw.get("request_options", {}).get("timeout_in_seconds")
        self.timeouts.append(limit)
        if limit is not None and limit < self.seconds:
            time.sleep(limit)
            raise TimeoutError("read timed out")
        time.sleep(self.seconds)
        return NS(choices=[NS(message=NS(content="late", tool_calls=None))])


def test_slow_answer_times_out_and_keeps_the_conversation(tmp_path):
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    slow = SlowSarvam(3)
    agent = SarvamAgent(Actions(reg, Tracker(tmp_path / "t.db")), "sarvam-105b-conversations", "k",
                        client=slow, answer_seconds=1.5)
    s = Session(lang="en")
    s.messages = [{"role": "user", "content": "earlier"}, {"role": "assistant", "content": "earlier reply"}]
    with pytest.raises(TimeoutError):
        agent.respond(s, "My PM-KISAN money has not come")   # first call takes longer than the budget left
    assert [m["content"] for m in s.messages] == ["earlier", "earlier reply"]   # only the failed turn is dropped
    assert slow.timeouts == [2] and slow.timeouts[0] <= 2                       # the budget reached the request (rounded up)


def test_api_answers_offline_when_the_ai_is_too_slow(monkeypatch):
    from fastapi.testclient import TestClient

    import app.main as main

    class TooSlow:
        name, model = "sarvam", "sarvam-105b-conversations"

        def respond(self, s, text):
            raise TimeoutError("no answer within 8s")

    monkeypatch.setattr(main, "claude_agent", TooSlow())
    c = TestClient(main.app)
    sid = c.post("/api/session", json={"lang": "ta"}).json()["session_id"]
    r = c.post("/api/chat", json={"session_id": sid, "text": "பிஎம் கிசான் பணம் வரவில்லை"}).json()
    assert r["agent"] == "offline" and "155261" in r["reply"]


# ---------------- listening and speaking: Bhashini as the fallback ----------------
@pytest.fixture
def fake_bhashini():
    seen = []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append({"path": self.path, "headers": dict(self.headers), "body": body})
            port = self.server.server_port
            if self.path == "/config":
                task = body["pipelineTasks"][0]["taskType"]
                out = {"pipelineResponseConfig": [{"taskType": task, "config": [
                           {"serviceId": f"ai4bharat/{task}-ta", "language": {"sourceLanguage": "ta"}}]}],
                       "pipelineInferenceAPIEndPoint": {"callbackUrl": f"http://127.0.0.1:{port}/compute",
                                                        "inferenceApiKey": {"name": "Authorization", "value": "infer-key"}}}
            else:
                task = body["pipelineTasks"][0]["taskType"]
                out = {"pipelineResponse": [
                    {"taskType": "asr", "output": [{"source": "பிஎம் கிசான் பணம் வரவில்லை"}]} if task == "asr" else
                    {"taskType": "tts", "audio": [{"audioContent": base64.b64encode(b"RIFFwav").decode()}]}]}
            data = json.dumps(out).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/config", seen
    srv.shutdown()


def _speech(monkeypatch, **env):
    for k in ("WISPR_API_KEY", "SARVAM_API_KEY", "VELAN_SARVAM_VOICE", "BHASHINI_USER_ID", "BHASHINI_API_KEY",
              "BHASHINI_PIPELINE_ID", "VELAN_SPEECH_SECONDS"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    import app.config
    import app.core.bhashini
    import app.core.speech
    importlib.reload(app.config)
    importlib.reload(app.core.bhashini)
    return importlib.reload(app.core.speech)


BHASHINI = {"BHASHINI_USER_ID": "u", "BHASHINI_API_KEY": "k", "BHASHINI_PIPELINE_ID": "p"}


def test_sarvam_voice_is_off_unless_asked_for(monkeypatch):
    speech = _speech(monkeypatch, SARVAM_API_KEY="s")
    assert speech.stt_provider() == "sarvam" and not speech.tts_enabled()   # listening yes, paid voice no
    speech = _speech(monkeypatch, SARVAM_API_KEY="s", VELAN_SARVAM_VOICE="on")
    assert speech.tts_enabled()


def test_slow_sarvam_listening_hands_over_to_bhashini(monkeypatch, fake_bhashini):
    url, seen = fake_bhashini
    speech = _speech(monkeypatch, SARVAM_API_KEY="s", VELAN_SPEECH_SECONDS="0.3", **BHASHINI)
    monkeypatch.setattr(speech.bhashini, "CONFIG_URL", url)
    speech.bhashini._cache.clear()

    async def slow_sarvam(*a, **k):
        await asyncio.sleep(2)

    monkeypatch.setattr(speech, "_sarvam_transcribe", slow_sarvam)
    out = asyncio.run(speech.transcribe(b"RIFF....", "speech.wav", "audio/wav", "ta"))
    assert out == {"text": "பிஎம் கிசான் பணம் வரவில்லை", "language": "ta", "provider": "bhashini"}
    config, compute = seen[0], seen[1]
    assert config["headers"]["userID"] == "u" and config["headers"]["ulcaApiKey"] == "k"     # documented config call
    assert config["body"]["pipelineRequestConfig"] == {"pipelineId": "p"}
    assert compute["headers"]["Authorization"] == "infer-key"                                 # key from the config call
    asr = compute["body"]["pipelineTasks"][0]["config"]
    assert asr["serviceId"] == "ai4bharat/asr-ta" and asr["samplingRate"] == 16000


def test_bhashini_speaks_when_there_is_no_paid_voice(monkeypatch, fake_bhashini):
    url, seen = fake_bhashini
    speech = _speech(monkeypatch, **BHASHINI)
    monkeypatch.setattr(speech.bhashini, "CONFIG_URL", url)
    speech.bhashini._cache.clear()
    assert speech.tts_enabled()
    assert asyncio.run(speech.synthesize("வணக்கம்", "ta")) == b"RIFFwav"
    assert seen[-1]["body"]["inputData"]["input"][0]["source"] == "வணக்கம்"


def teardown_module():
    import app.config
    import app.core.bhashini
    import app.core.speech
    importlib.reload(app.config)
    importlib.reload(app.core.bhashini)
    importlib.reload(app.core.speech)
