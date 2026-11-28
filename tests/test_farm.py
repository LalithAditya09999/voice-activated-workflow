"""The farmer's profile and plan: Velan suggests, the farmer decides."""
import secrets
from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.actions import Actions, Session
from app.core.domains import load_registry
from app.core.farm import FarmStore, build_plan
from app.core.offline_agent import OfflineAgent
from app.core.tracker import Tracker
from app.main import app

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 11, 28)


@pytest.fixture(scope="module")
def reg():
    return load_registry(ROOT / "domains", ["farmer", "citizen"])


@pytest.fixture
def store(tmp_path):
    return FarmStore(tmp_path / "f.db")


def test_calendar_is_complete(reg):
    crops = reg.calendar["crops"]
    assert {"paddy", "banana", "coconut", "grapes", "vegetables"} <= set(crops)
    for spec in crops.values():
        for it in spec["items"]:
            assert ("days" in it) != ("months" in it), it["id"]
            for lang in ("en", "ta", "hi"):
                assert it["text"][lang] and it["why"][lang]
            if it["kind"] == "decision":
                assert len(it["options"]) >= 2, it["id"]
            if it.get("doc"):
                assert it["doc"] in reg.knowledge, it["doc"]


def test_suggestions_never_overwrite_the_farmers_own_value(store):
    store.set_fields("u", {"village": "Cumbum"})
    added = store.suggest("u", {"village": "Bodi", "land_acres": 2}, said="drip form")
    assert {s["field"] for s in added} == {"village", "land_acres"}
    data = store.get("u")
    assert data["fields"]["village"]["value"] == "Cumbum"  # still the farmer's
    assert "land_acres" not in data["fields"]               # nothing saved silently
    sid = next(s["id"] for s in data["suggestions"] if s["field"] == "land_acres")
    data = store.answer_suggestion("u", sid, accept=True)
    assert data["fields"]["land_acres"] == {**data["fields"]["land_acres"], "value": 2, "source": "farmer"}
    sid = data["suggestions"][0]["id"]
    data = store.answer_suggestion("u", sid, accept=False)
    assert data["fields"]["village"]["value"] == "Cumbum" and not data["suggestions"]


def test_plan_follows_the_farmers_dates_and_choices(reg, store):
    store.add_crop("u", "paddy", start=(TODAY - timedelta(days=20)).isoformat())
    plan = build_plan(store.get("u"), reg.calendar, "en", today=TODAY)
    assert plan["items"], "a paddy crop 20 days old has things coming up"
    item = plan["items"][0]
    assert item["why"] and item["key"]

    decision = next(i for i in plan["items"] if i["kind"] == "decision")
    assert decision["options"]  # Velan lists the options, it does not choose
    assert decision["state"] is None

    store.set_item("u", decision["key"], "chosen", choice=decision["options"][-1]["id"])
    store.set_item("u", item["key"], "not_for_me")
    plan2 = build_plan(store.get("u"), reg.calendar, "en", today=TODAY)
    keys = {i["key"] for i in plan2["items"]}
    assert decision["key"] not in keys and item["key"] not in keys
    assert plan2["hidden"] == 1
    assert any(d["state"]["choice"] == decision["options"][-1]["id"] for d in plan2["done"])

    # the farmer moves something: it follows their date
    other = next(i for i in plan2["items"])
    moved = (TODAY + timedelta(days=10)).isoformat()
    store.set_item("u", other["key"], "later", moved_to=moved)
    plan3 = build_plan(store.get("u"), reg.calendar, "en", today=TODAY)
    assert next(i for i in plan3["items"] if i["key"] == other["key"])["due"] == moved


def test_preferred_style_reorders_but_never_removes_options(reg, store):
    store.add_crop("u", "paddy", start=(TODAY - timedelta(days=20)).isoformat())
    def topdress(style):
        store.set_prefs("u", {"style": style})
        items = build_plan(store.get("u"), reg.calendar, "en", today=TODAY, horizon=60)["items"]
        return next((i for i in items if "topdress" in i["key"]), None)
    organic, conventional = topdress("organic"), topdress("conventional")
    assert organic and conventional
    assert organic["options"][0]["id"] == "organic" and conventional["options"][0]["id"] == "chemical"
    assert {o["id"] for o in organic["options"]} == {o["id"] for o in conventional["options"]}


def test_perennials_and_own_reminders(reg, store):
    store.add_crop("u", "coconut")
    store.add_own("u", "Pay the tractor driver", (TODAY + timedelta(days=2)).isoformat())
    plan = build_plan(store.get("u"), reg.calendar, "ta", today=TODAY)
    kinds = {i["kind"] for i in plan["items"]}
    assert "own" in kinds
    assert any("coconut" in i["key"] or i["crop"] for i in plan["items"] if i["kind"] != "own")


def test_offline_agent_presents_decisions_as_the_farmers_call(reg, tmp_path):
    actions = Actions(reg, Tracker(tmp_path / "t.db"))
    agent = OfflineAgent(actions)
    s = Session(lang="en", user_id="farmer-1")
    assert "My farm" in agent.respond(s, "what should I do this week")
    actions.farm.add_crop("farmer-1", "paddy", start=(date.today() + timedelta(days=5)).isoformat())
    reply = agent.respond(s, "what should I do this week")
    assert "your call" in reply.lower() and "suggestions" in reply
    assert any(e["type"] == "plan" for e in s.events)
    ta = Session(lang="ta", user_id="farmer-1")
    assert "உங்கள் முடிவு" in agent.respond(ta, "இந்த வாரம் என்ன செய்ய வேண்டும்")


def test_submitted_form_details_become_suggestions_not_saved_values(reg, tmp_path):
    actions = Actions(reg, Tracker(tmp_path / "t.db"))
    s = Session(lang="en", user_id="farmer-2")
    actions._notice_profile(s, {"village": "Bodi", "phone": "9876543210", "aadhaar": "123412341234"})
    data = actions.farm.get("farmer-2")
    assert not data["fields"]
    assert {x["field"] for x in data["suggestions"]} == {"village", "phone"}  # never Aadhaar


def test_farm_and_plan_api():
    c = TestClient(app)
    uid = "api-" + secrets.token_hex(3)
    f = c.put("/api/farm", json={"user_id": uid, "fields": {"village": "Theni"}, "prefs": {"style": "organic"}}).json()
    assert f["fields"]["village"]["source"] == "farmer" and f["prefs"]["style"] == "organic"
    assert any(o["id"] == "paddy" for o in f["crop_options"])
    f = c.post("/api/farm/crops", json={"user_id": uid, "crop": "paddy",
                                        "start": (date.today() - timedelta(days=20)).isoformat()}).json()
    crop_id = f["crops"][0]["id"]
    assert c.post("/api/farm/crops", json={"user_id": uid, "crop": "paddy", "start": "28/11"}).status_code == 422
    plan = c.get("/api/plan", params={"user_id": uid, "lang": "ta"}).json()
    assert plan["has_crops"] and plan["items"]
    key = plan["items"][0]["key"]
    plan = c.post(f"/api/plan/items/{key}", json={"user_id": uid, "status": "done"}).json()
    assert key not in {i["key"] for i in plan["items"]}
    plan = c.post(f"/api/plan/items/{key}", json={"user_id": uid, "status": "open"}).json()
    assert key in {i["key"] for i in plan["items"]}  # undo works
    plan = c.post("/api/plan/own", json={"user_id": uid, "text": "Call the FPO", "date": date.today().isoformat()}).json()
    assert any(i["kind"] == "own" for i in plan["items"])
    f = c.delete(f"/api/farm/crops/{crop_id}", params={"user_id": uid}).json()
    assert not f["crops"]
