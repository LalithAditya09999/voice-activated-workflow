"""Answers in the farmer's language, "which crop?" instead of guessing, and weather questions."""
import json
from pathlib import Path

import pytest

from app.core.actions import Actions, Session
from app.core.domains import load_registry
from app.core.offline_agent import OfflineAgent
from app.core.tracker import Tracker

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def reg():
    return load_registry(ROOT / "domains", ["farmer", "citizen"])


@pytest.fixture
def agent(reg, tmp_path):
    return OfflineAgent(Actions(reg, Tracker(tmp_path / "t.db")))


def talk(agent, lang, *lines, user="u1"):
    s = Session(lang=lang, user_id=user)
    out = []
    for line in lines:
        s.events = []
        out.append(agent.respond(s, line))
    return s, out


def test_every_fact_exists_in_all_three_languages(reg):
    for pack in ("farmer", "citizen"):
        facts = json.loads((ROOT / "domains" / pack / "facts.json").read_text(encoding="utf-8"))
        for doc_id, intents in facts.items():
            if doc_id.startswith("_"):
                continue
            assert doc_id in reg.knowledge
            for intent, text in intents.items():
                assert intent in {"amount", "when", "eligible", "where", "documents"}, intent
                assert all(text.get(lang) for lang in ("en", "ta", "hi")), (doc_id, intent)


def test_follow_ups_answer_in_tamil_and_hindi(agent):
    _, r = talk(agent, "ta", "கிசான் கடன் அட்டை பற்றி சொல்லுங்கள்", "வட்டி எவ்வளவு?", "எங்கே வாங்குவது?")
    assert "4%" in r[1] and "வட்டி" in r[1]
    assert "கூட்டுறவு" in r[2]
    _, r = talk(agent, "hi", "मुझे पेंशन चाहिए", "कितना मिलेगा?", "कौन पात्र है?")
    assert "₹1,200" in r[1] and "महीना" in r[1]
    assert "60 साल" in r[2]


def test_asks_which_crop_instead_of_guessing(agent):
    s, r = talk(agent, "ta", "என்னென்ன உரம் தரணும்")
    assert r[0] == "இது எந்தப் பயிருக்கு?" and s.pending_crop_question
    choices = [e for e in s.events if e["type"] == "suggestions"][-1]["data"]
    assert "நெல்" in [c["label"] for c in choices]
    s.events = []
    reply = agent.respond(s, "தென்னை")
    assert reply.startswith("தென்னை:") and not s.pending_crop_question


def test_crop_answer_comes_from_that_crops_guide(agent):
    _, r = talk(agent, "en", "what fertiliser should I give?", "Paddy")
    assert r[1].startswith("For paddy") and "3 to 4 split doses" in r[1]   # the practical paddy steps


def test_uses_the_farmers_only_crop_without_asking(agent):
    agent.a.farm.add_crop("banana-farmer", "banana", start="2026-09-01")
    _, r = talk(agent, "en", "what fertiliser should I give?", user="banana-farmer")
    assert r[0].startswith("For Banana:") and "weekly doses" in r[0]


def test_uses_the_topics_crop(agent):
    _, r = talk(agent, "en", "How do I take care of coconut trees", "what about pests?")
    assert "rhinoceros beetle" in r[1]


def test_general_questions_are_not_asked_which_crop(agent):
    _, r = talk(agent, "en", "chemical or organic fertiliser, which is better?")
    assert "Which crop" not in r[0]


@pytest.mark.parametrize("lang,question", [("en", "will it rain tomorrow?"), ("ta", "நாளை மழை வருமா?"),
                                           ("hi", "कल बारिश होगी क्या?")])
def test_weather_questions_point_to_the_forecast(agent, lang, question):
    _, r = talk(agent, lang, question)
    assert "Meghdoot" in r[0]


def test_crop_damage_still_goes_to_insurance(agent):
    _, r = talk(agent, "en", "Rain destroyed my paddy yesterday")
    assert "72 hours" in r[0]


# ---------------- practical "what to do" answers ----------------
def test_every_practical_answer_has_steps_in_all_three_languages(reg):
    assert len(reg.howto) >= 8
    for card in reg.howto:
        assert card["doc"] in reg.knowledge, card["id"]
        for lang in ("en", "ta", "hi"):
            assert card["answer"].get(lang), (card["id"], lang)
            assert 2 <= len(card["steps"].get(lang, [])) <= 5, (card["id"], lang)
        assert len({len(card["steps"][lang]) for lang in ("en", "ta", "hi")}) == 1, card["id"]  # same steps in each language


@pytest.mark.parametrize("lang,question,expect", [
    ("en", "My PM-KISAN money has not come", "155261"),
    ("ta", "பிஎம் கிசான் பணம் வரவில்லை", "155261"),
    ("en", "Red palm weevil is attacking my coconut tree", "pheromone traps"),
    ("ta", "தென்னை மரத்தில் காண்டாமிருக வண்டு", "மெட்டாரைசியம்"),
    ("en", "banana leaves are turning yellow", "Panama wilt"),
    ("en", "How do I make jeevamirtham?", "200 litres"),
    ("en", "where can I sell my tomatoes for a good price?", "Uzhavar Sandhai"),
    ("hi", "मेरी पेंशन नहीं आई", "तहसीलदार"),
])
def test_problems_get_practical_steps(agent, lang, question, expect):
    s, r = talk(agent, lang, question)
    assert expect in r[0]
    assert any(e["type"] == "steps" for e in s.events)


def test_which_is_better_still_gets_both_sides_not_steps(agent):
    s, r = talk(agent, "en", "Chemical fertiliser or organic — which is better for my paddy?")
    assert "Common practice" in r[0] and not any(e["type"] == "steps" for e in s.events)


def test_farming_advice_does_not_say_check_the_rules(agent):
    _, r = talk(agent, "en", "How do I take care of coconut trees")
    assert "rules" not in r[0]
