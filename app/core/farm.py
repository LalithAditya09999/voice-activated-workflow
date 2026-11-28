"""The farmer's own profile and weekly plan. Velan assists, the farmer decides.

Principles enforced here, not just in prompts:
* The farmer's word wins. Values the farmer set ("farmer") are never overwritten by Velan.
* Nothing is learned silently. What Velan picks up from a conversation becomes a *suggestion*
  that the farmer accepts or rejects.
* Every plan item is a suggestion with a reason. The farmer can mark it done, move it, or turn it
  off ("not for me"), and that choice is remembered.
* "Decision" items are the farmer's call: Velan lists the options (ordered by the farmer's
  preferred style, never filtered) and records the farmer's choice. It never chooses.
* The farmer can add their own reminders.
"""
from __future__ import annotations

import json
import secrets
import sqlite3
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

from .forms import t

PROFILE_FIELDS = {
    "name": {"en": "Name", "ta": "பெயர்", "hi": "नाम"},
    "village": {"en": "Village", "ta": "கிராமம்", "hi": "गाँव"},
    "district": {"en": "District", "ta": "மாவட்டம்", "hi": "ज़िला"},
    "land_acres": {"en": "Land (acres)", "ta": "நிலம் (ஏக்கர்)", "hi": "ज़मीन (एकड़)"},
    "water_source": {"en": "Water source", "ta": "நீர் ஆதாரம்", "hi": "पानी का स्रोत"},
    "phone": {"en": "Mobile", "ta": "மொபைல்", "hi": "मोबाइल"},
}
STYLES = ("organic", "both", "conventional")
STATUSES = ("done", "later", "not_for_me", "chosen", "open")


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _empty() -> dict:
    return {"fields": {}, "crops": [], "prefs": {"style": "both", "reminders": True},
            "plan": {}, "own": [], "suggestions": []}


class FarmStore:
    def __init__(self, db_path: Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(db_path), check_same_thread=False)
        self._db.execute("CREATE TABLE IF NOT EXISTS farm (user_id TEXT PRIMARY KEY, data TEXT NOT NULL)")
        self._db.commit()

    def get(self, user_id: str) -> dict:
        row = self._db.execute("SELECT data FROM farm WHERE user_id=?", (user_id,)).fetchone()
        data = _empty()
        if row:
            data.update(json.loads(row[0]))
        return data

    def save(self, user_id: str, data: dict) -> dict:
        with self._lock:
            self._db.execute("INSERT INTO farm VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET data=excluded.data",
                             (user_id, json.dumps(data, ensure_ascii=False)))
            self._db.commit()
        return data

    # ---------------- profile: the farmer edits, Velan only suggests ----------------
    def set_fields(self, user_id: str, values: dict) -> dict:
        data = self.get(user_id)
        for k, v in values.items():
            if k not in PROFILE_FIELDS:
                continue
            if v in (None, ""):
                data["fields"].pop(k, None)
            else:
                data["fields"][k] = {"value": v, "source": "farmer", "updated": _now()}
            data["suggestions"] = [s for s in data["suggestions"] if s.get("field") != k]
        return self.save(user_id, data)

    def suggest(self, user_id: str, values: dict, said: str = "") -> list[dict]:
        """Queue what Velan noticed. Never overwrites a value the farmer set or already has."""
        data, added = self.get(user_id), []
        for k, v in values.items():
            if k not in PROFILE_FIELDS or v in (None, ""):
                continue
            current = data["fields"].get(k)
            if current and current["value"] == v:
                continue
            if any(s.get("field") == k and s["value"] == v for s in data["suggestions"]):
                continue
            s = {"id": secrets.token_hex(4), "field": k, "value": v, "said": said, "created": _now()}
            data["suggestions"].append(s)
            added.append(s)
        self.save(user_id, data)
        return added

    def answer_suggestion(self, user_id: str, sid: str, accept: bool) -> dict:
        data = self.get(user_id)
        for s in list(data["suggestions"]):
            if s["id"] == sid:
                data["suggestions"].remove(s)
                if accept and s.get("field"):
                    data["fields"][s["field"]] = {"value": s["value"], "source": "farmer", "updated": _now()}
                if accept and s.get("crop"):
                    data["crops"].append({**s["crop"], "id": secrets.token_hex(4), "source": "farmer"})
        return self.save(user_id, data)

    def add_crop(self, user_id: str, crop: str, start: str | None = None, acres=None, label: str = "") -> dict:
        data = self.get(user_id)
        data["crops"].append({"id": secrets.token_hex(4), "crop": crop, "start": start or None,
                              "acres": acres, "label": label, "source": "farmer"})
        return self.save(user_id, data)

    def update_crop(self, user_id: str, crop_id: str, changes: dict) -> dict:
        data = self.get(user_id)
        for c in data["crops"]:
            if c["id"] == crop_id:
                c.update({k: v for k, v in changes.items() if k in ("crop", "start", "acres", "label")})
                c["source"] = "farmer"
        return self.save(user_id, data)

    def remove_crop(self, user_id: str, crop_id: str) -> dict:
        data = self.get(user_id)
        data["crops"] = [c for c in data["crops"] if c["id"] != crop_id]
        return self.save(user_id, data)

    def set_prefs(self, user_id: str, prefs: dict) -> dict:
        data = self.get(user_id)
        if prefs.get("style") in STYLES:
            data["prefs"]["style"] = prefs["style"]
        if "reminders" in prefs:
            data["prefs"]["reminders"] = bool(prefs["reminders"])
        return self.save(user_id, data)

    # ---------------- plan: suggestions the farmer controls ----------------
    def set_item(self, user_id: str, key: str, status: str, choice: str | None = None,
                 moved_to: str | None = None, note: str = "") -> dict:
        if status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")
        data = self.get(user_id)
        if status == "open":
            data["plan"].pop(key, None)
        else:
            data["plan"][key] = {"status": status, "choice": choice, "moved_to": moved_to, "note": note, "updated": _now()}
        return self.save(user_id, data)

    def add_own(self, user_id: str, text: str, on: str) -> dict:
        data = self.get(user_id)
        data["own"].append({"id": secrets.token_hex(4), "text": text, "date": on})
        return self.save(user_id, data)

    def remove_own(self, user_id: str, own_id: str) -> dict:
        data = self.get(user_id)
        data["own"] = [o for o in data["own"] if o["id"] != own_id]
        return self.save(user_id, data)


def _windows(item: dict, crop: dict, today: date) -> list[tuple[str, date, date]]:
    """(cycle key, from, to) occurrences of a calendar item near today."""
    out = []
    if "days" in item and crop.get("start"):
        start = date.fromisoformat(crop["start"])
        out.append((crop["start"], start + timedelta(days=item["days"][0]), start + timedelta(days=item["days"][1])))
    elif "months" in item:
        for offset in (0, 1):
            y, m = today.year + (today.month - 1 + offset) // 12, (today.month - 1 + offset) % 12 + 1
            if m in item["months"]:
                first = date(y, m, 1)
                last = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1))
                out.append((f"{y}-{m:02d}", first, last))
                if len(item["months"]) == 12:
                    break  # monthly tasks: just this month's
    return out


def build_plan(farm: dict, calendar: dict, lang: str, today: date | None = None,
               applications: list[dict] | None = None, horizon: int = 21) -> dict:
    """Suggested items for the coming weeks, with the farmer's own choices applied."""
    today = today or date.today()
    lo, hi = today - timedelta(days=7), today + timedelta(days=horizon)
    style = farm["prefs"].get("style", "both")
    items, done, hidden = [], [], 0

    def apply(key: str, entry: dict, due: date):
        nonlocal hidden
        state = farm["plan"].get(key)
        if state and state.get("moved_to"):
            due = date.fromisoformat(state["moved_to"])
        entry.update(key=key, due=due.isoformat(), state=state)
        if state and state["status"] == "not_for_me":
            hidden += 1
        elif state and state["status"] in ("done", "chosen"):
            done.append(entry)
        elif lo <= due <= hi:
            items.append(entry)

    for crop in farm["crops"]:
        spec = calendar["crops"].get(crop["crop"])
        if not spec:
            continue
        crop_name = crop.get("label") or t(spec["name"], lang)
        for it in spec["items"]:
            for cycle, start, end in _windows(it, crop, today):
                if end < lo or start > hi:
                    continue
                opts = it.get("options", [])
                # the preferred style is shown first; nothing is removed
                if style == "organic":
                    opts = sorted(opts, key=lambda o: 0 if o["id"] == "organic" else 1)
                elif style == "conventional":
                    opts = sorted(opts, key=lambda o: 0 if o["id"] == "chemical" else 1)
                entry = {
                    "kind": it["kind"], "crop": crop_name, "crop_id": crop["id"],
                    "text": t(it["text"], lang), "why": t(it.get("why", ""), lang), "doc": it.get("doc"),
                    "options": [{"id": o["id"], "label": t(o, lang)} for o in opts],
                    "window": [start.isoformat(), end.isoformat()],
                }
                apply(f"{crop['id']}:{it['id']}:{cycle}", entry, max(start, today) if start <= today <= end else start)
    for app in applications or []:
        if app.get("status") in ("done", "closed") or not app.get("follow_up_on"):
            continue
        entry = {"kind": "task", "crop": "", "crop_id": None, "text": f"{app['title']} ({app['id']})",
                 "why": {"en": "Follow up on your application.", "ta": "உங்கள் விண்ணப்பத்தின் நிலையை விசாரியுங்கள்.",
                         "hi": "अपने आवेदन की स्थिति पता करें।"}.get(lang, "Follow up on your application."),
                 "doc": None, "options": [], "window": [app["follow_up_on"], app["follow_up_on"]]}
        apply(f"app:{app['id']}", entry, date.fromisoformat(app["follow_up_on"]))
    for own in farm["own"]:
        entry = {"kind": "own", "crop": "", "crop_id": None, "text": own["text"], "why": "", "doc": None,
                 "options": [], "window": [own["date"], own["date"]], "own_id": own["id"]}
        apply(f"own:{own['id']}", entry, date.fromisoformat(own["date"]))
    items.sort(key=lambda e: e["due"])
    return {"today": today.isoformat(), "items": items, "done": done[-10:], "hidden": hidden}
