"""Sarvam conversation mode, with a fake Sarvam client: no key or network needed."""
import json
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from app.core.actions import Actions, Session
from app.core.domains import load_registry
from app.core.sarvam_agent import FUNCTIONS, SarvamAgent
from app.core.tracker import Tracker

ROOT = Path(__file__).resolve().parent.parent


def reply(content=None, calls=()):
    tool_calls = [NS(id=f"call_{i}", function=NS(name=name, arguments=json.dumps(args))) for i, (name, args) in enumerate(calls)]
    return NS(choices=[NS(message=NS(content=content, tool_calls=tool_calls or None),
                          finish_reason="tool_calls" if calls else "stop")])


class FakeSarvam:
    """Plays back scripted responses and records every request."""
    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests = []
        self.chat = self

    def completions(self, **kw):
        self.requests.append(kw)
        return self.responses.pop(0)


@pytest.fixture
def agent_with(tmp_path):
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])

    def make(*responses):
        fake = FakeSarvam(*responses)
        return SarvamAgent(Actions(reg, Tracker(tmp_path / "t.db")), "sarvam-105b-conversations", "test-key", client=fake), fake
    return make


def test_tools_are_offered_in_openai_format():
    names = {f["function"]["name"] for f in FUNCTIONS}
    assert {"search_knowledge", "start_form", "set_form_fields", "submit_form"} <= names
    assert all(f["type"] == "function" and "parameters" in f["function"] for f in FUNCTIONS)


def test_every_turn_carries_velans_checked_notes(agent_with):
    agent, fake = agent_with(reply("சரிபாருங்கள்."))
    s = Session(lang="ta")
    agent.respond(s, "பிஎம் கிசான் பணம் வரவில்லை")
    sent = fake.requests[0]["messages"][-1]["content"]
    assert "155261" in sent and "practical_steps" in sent          # the PM-KISAN steps reach the model
    assert fake.requests[0]["messages"][0]["role"] == "system"
    assert any(e["type"] == "steps" for e in s.events)              # and the screen shows them


def test_tool_loop_runs_velans_tools_and_returns_plain_speech(agent_with):
    agent, fake = agent_with(reply(calls=[("start_form", {"form_id": "drip_irrigation"})]),
                             reply("**சரி!** உங்கள் முழுப் பெயர் என்ன?"))
    s = Session(lang="ta")
    out = agent.respond(s, "சொட்டு நீர் பாசனத்துக்கு விண்ணப்பிக்கணும்")
    assert s.form and s.form.form["id"] == "drip_irrigation"        # the tool really ran
    assert out == "சரி! உங்கள் முழுப் பெயர் என்ன?"                    # markdown stripped for speech
    tool_msg = fake.requests[1]["messages"][-1]
    assert tool_msg["role"] == "tool" and tool_msg["tool_call_id"] == "call_0"


def test_short_follow_ups_are_searched_with_the_last_question(agent_with):
    agent, fake = agent_with(reply("..."), reply("..."))
    s = Session(lang="ta")
    agent.respond(s, "கிசான் கடன் அட்டை பற்றி சொல்லுங்கள்")
    agent.respond(s, "வட்டி எவ்வளவு?")
    assert "4%" in fake.requests[1]["messages"][-1]["content"]       # KCC interest, not a random article


def test_api_falls_back_to_offline_when_sarvam_fails(monkeypatch):
    from fastapi.testclient import TestClient

    import app.main as main

    class Down:
        name, model = "sarvam", "sarvam-105b-conversations"

        def respond(self, s, text):
            raise ConnectionError("sarvam unreachable")

    monkeypatch.setattr(main, "claude_agent", Down())
    c = TestClient(main.app)
    sid = c.post("/api/session", json={"lang": "en"}).json()["session_id"]
    r = c.post("/api/chat", json={"session_id": sid, "text": "My PM-KISAN money has not come"}).json()
    assert r["agent"] == "offline" and "155261" in r["reply"]
