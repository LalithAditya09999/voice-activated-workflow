"""Whole conversations: follow-up questions stay on the topic until the farmer changes it."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.actions import Actions, Session
from app.core.domains import load_registry
from app.core.offline_agent import OfflineAgent
from app.core.tracker import Tracker
from app.main import app

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def reg():
    return load_registry(ROOT / "domains", ["farmer", "citizen"])


@pytest.fixture
def talk(reg, tmp_path):
    agent = OfflineAgent(Actions(reg, Tracker(tmp_path / "t.db")))

    def run(lang, *lines):
        s = Session(lang=lang)
        out = []
        for line in lines:
            s.events = []
            out.append(agent.respond(s, line))
        return s, out
    return run


def test_drip_follow_ups_stay_on_drip(talk):
    s, r = talk("en", "Tell me about drip irrigation subsidy", "no", "how much will I get?",
                "what documents do I need?", "where do I apply?", "yes")
    assert "Drip" in r[1]                                   # "no" keeps the topic
    assert "100%" in r[2] and "Drip" in r[2]                # amount from the drip article, not paddy
    assert "Aadhaar" in r[3] and "Chitta" in r[3]           # the drip form's document list
    assert "Horticulture" in r[4]                           # where to apply
    assert s.form and s.form.form["id"] == "drip_irrigation"  # "yes" still starts the application


def test_farming_follow_ups_find_the_right_lines(talk):
    _, r = talk("en", "How do I take care of coconut trees", "what about pests?", "and fertiliser?", "tell me more")
    assert "rhinoceros beetle" in r[1]
    assert "Fertiliser" in r[2] and "palm" in r[2]
    assert r[3].startswith("About Coconut") and r[3] != r[2]   # more, not a repeat and not goat farming


def test_tamil_follow_ups_answer_in_tamil(talk):
    _, r = talk("ta", "பிஎம் கிசான் பற்றி சொல்லுங்கள்", "எவ்வளவு கிடைக்கும்?", "என்ன ஆவணங்கள்?")
    assert "₹6,000" in r[1]
    assert "ஆதார்" in r[2] and "பட்டா" in r[2]


def test_amounts_are_real_amounts(talk):
    _, r = talk("hi", "मुझे पेंशन चाहिए", "कितना मिलेगा?")
    assert "₹1,200" in r[1]                                  # not "60 years"


def test_naming_a_new_scheme_changes_topic(talk):
    s, r = talk("en", "Tell me about drip irrigation subsidy", "I want a solar pump", "how much?")
    assert s.topic["service"] == "solar_pump"
    assert "30%" in r[2]


def test_no_topic_means_no_guessing_from_old_context(talk):
    s, r = talk("en", "how much will I get?")
    assert not r[0].startswith("About")                      # nothing to follow up on: a normal search


def test_screen_gets_topic_and_suggestions_and_can_forget():
    c = TestClient(app)
    sid = c.post("/api/session", json={"lang": "en", "user_id": "conv-test"}).json()["session_id"]
    ev = c.post("/api/chat", json={"session_id": sid, "text": "Tell me about drip irrigation subsidy"}).json()["events"]
    assert any(e["type"] == "topic" for e in ev)
    sugg = next(e for e in ev if e["type"] == "suggestions")["data"]
    assert {x["label"] for x in sugg} >= {"How much?", "Documents"}
    assert c.post(f"/api/session/{sid}/forget-topic").json() == {"ok": True}
    r = c.post("/api/chat", json={"session_id": sid, "text": "how much will I get?"}).json()
    assert not r["reply"].startswith("About Drip")             # forgotten: no longer answers about drip
