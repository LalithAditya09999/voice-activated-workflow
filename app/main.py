"""HTTP API + static web app.

Run:  uvicorn app.main:app --reload --port 3000   (or: docker compose up --build)
"""
from __future__ import annotations

import logging
from datetime import date

import anthropic
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import config
from .core import speech
from .core.actions import Actions, Session
from .core.domains import load_registry
from .core.farm import PROFILE_FIELDS, STATUSES, STYLES, build_plan
from .core.forms import render_application_html, t
from .core.limits import DailyLimits
from .core.offline_agent import OfflineAgent
from .core.tracker import Tracker

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("velan")

registry = load_registry(config.DOMAINS_DIR, config.ENABLED_DOMAINS)
tracker = Tracker(config.DB_PATH)
limits = DailyLimits(config.DB_PATH.with_name("usage.db"))
actions = Actions(registry, tracker)
offline_agent = OfflineAgent(actions)
claude_agent = None
if config.use_claude():
    from .core.claude_agent import ClaudeAgent

    claude_agent = ClaudeAgent(actions, config.MODEL)
elif config.use_sarvam_chat():
    from .core.sarvam_agent import SarvamAgent

    claude_agent = SarvamAgent(actions, config.SARVAM_CHAT_MODEL, config.SARVAM_API_KEY,
                               answer_seconds=config.ANSWER_SECONDS)

sessions: dict[str, Session] = {}

LIMIT_NOTE = {
    "en": "(You've used today's AI assistant limit, so I'm answering in simple mode. It resets tomorrow.)",
    "ta": "(இன்றைய AI உதவி வரம்பு முடிந்தது, அதனால் எளிய முறையில் பதில் சொல்கிறேன். நாளை மீண்டும் கிடைக்கும்.)",
    "hi": "(आज की AI सहायता की सीमा पूरी हो गई, इसलिए मैं सरल तरीके से जवाब दे रहा हूँ। कल फिर मिलेगी।)",
}


def visitor_ip(request: Request) -> str:
    """The visitor's address. Behind Render's proxy it is the first X-Forwarded-For entry."""
    forwarded = request.headers.get("x-forwarded-for", "")
    return (forwarded.split(",")[0].strip() if forwarded else "") or (request.client.host if request.client else "")

app = FastAPI(title="Velan — voice-first government & farm helper")


class NewSession(BaseModel):
    lang: str = config.DEFAULT_LANG
    user_id: str = "demo-user"


class ChatIn(BaseModel):
    session_id: str
    text: str
    lang: str | None = None


class TTSIn(BaseModel):
    text: str
    lang: str = config.DEFAULT_LANG


def _session(session_id: str) -> Session:
    s = sessions.get(session_id)
    if not s:
        raise HTTPException(404, "session not found — start a new one")
    return s


@app.get("/api/config")
def get_config():
    return {
        "agent": claude_agent.name if claude_agent else "offline",
        "model": claude_agent.model if claude_agent else None,
        "server_speech": speech.enabled(),
        "server_stt": speech.stt_enabled(),
        "server_tts": speech.tts_enabled(),
        "stt_provider": speech.stt_provider(),
        "languages": config.LANGUAGES,
        "default_lang": config.DEFAULT_LANG,
        "domains": {k: {"name": v.get("name"), "description": v.get("description")} for k, v in registry.domains.items()},
    }


@app.get("/api/services")
def get_services(lang: str = "en"):
    return [
        {"id": s.id, "domain": s.domain, "title": t(s.title, lang), "form": s.form,
         "example": t(registry.domains[s.domain].get("examples", {}).get(s.id, ""), lang)}
        for s in registry.services.values()
    ]


@app.post("/api/session")
def new_session(body: NewSession):
    s = Session(lang=body.lang if body.lang in config.LANGUAGES else config.DEFAULT_LANG, user_id=body.user_id)
    s.farming_style = actions.farm.get(s.user_id)["prefs"].get("style", "both")
    sessions[s.id] = s
    return {"session_id": s.id, "greeting": offline_agent.respond(s, "")}


@app.post("/api/chat")
def chat(body: ChatIn, request: Request):
    s = _session(body.session_id)
    if body.lang in config.LANGUAGES and body.lang != s.lang:
        s.lang = body.lang
    s.events = []
    agent_used = "offline"
    try:
        allowed = bool(claude_agent) and limits.take(
            "ai", [f"user:{s.user_id}", f"ip:{visitor_ip(request)}"], config.AI_TURNS_PER_VISITOR, config.AI_TURNS_TOTAL)
        if allowed:
            reply = claude_agent.respond(s, body.text)
            agent_used = claude_agent.name
        else:
            reply = offline_agent.respond(s, body.text)
            if claude_agent and not s.limit_noticed:   # over today's limit: say so once, keep helping offline
                s.limit_noticed = True
                reply = f"{reply} {t(LIMIT_NOTE, s.lang)}"
    except (anthropic.APIConnectionError, anthropic.RateLimitError, anthropic.InternalServerError,
            anthropic.AuthenticationError, anthropic.PermissionDeniedError) as e:
        # keep the conversation alive on flaky networks: answer this turn offline
        log.warning("Claude unavailable (%s); answering offline", type(e).__name__)
        reply = offline_agent.respond(s, body.text)
    except anthropic.APIStatusError as e:
        log.error("Claude API error %s: %s", e.status_code, e.message)
        raise HTTPException(502, "assistant error") from e
    except Exception as e:   # Sarvam (or any AI service) down or slow: answer this turn offline
        if not claude_agent or claude_agent.name == "claude":
            raise
        log.warning("%s unavailable or too slow (%s); answering offline", claude_agent.name, type(e).__name__)
        reply = offline_agent.respond(s, body.text)
    return {
        "reply": reply,
        "agent": agent_used,
        "events": s.events,
        "form": s.form.to_state(s.lang) if s.form else None,
    }


@app.post("/api/session/{session_id}/forget-topic")
def forget_topic(session_id: str):
    """The farmer tapped ✕ on "Talking about …": the next question starts fresh."""
    s = _session(session_id)
    s.topic = None
    s.pending_service = None
    return {"ok": True}


@app.post("/api/stt")
async def stt(request: Request, audio: UploadFile = File(...), lang: str = Form(config.DEFAULT_LANG),
              user_id: str = Form("")):
    if not speech.stt_enabled():
        raise HTTPException(501, "server speech-to-text not configured; use browser recognition")
    if not limits.take("stt", [f"user:{user_id}" if user_id else "", f"ip:{visitor_ip(request)}"],
                       config.STT_PER_VISITOR, config.STT_TOTAL):
        # over today's limit: the phone falls back to its own (free) speech recognition
        raise HTTPException(429, "today's speech limit reached; use browser recognition")
    data = await audio.read()
    try:
        return await speech.transcribe(data, audio.filename or "speech.wav", audio.content_type or "audio/wav", lang)
    except Exception as e:   # the browser falls back to its own recognition
        log.warning("speech-to-text failed (%s)", type(e).__name__)
        raise HTTPException(502, "speech-to-text provider failed") from e


@app.post("/api/tts")
async def tts(body: TTSIn):
    if not speech.tts_enabled():
        raise HTTPException(501, "server text-to-speech not configured; use browser voices")
    audio = await speech.synthesize(body.text, body.lang)
    return Response(content=audio, media_type="audio/wav")


@app.get("/api/applications")
def applications(user_id: str = "demo-user"):
    return tracker.list(user_id)


@app.get("/api/applications/{app_id}/print", response_class=HTMLResponse)
def print_application(app_id: str):
    a = tracker.get(app_id)
    if not a:
        raise HTTPException(404, "application not found")
    form = registry.forms[a["form_id"]]
    return render_application_html(form, a["values"], a["id"], a["created_at"])


# ---------------- My farm and This week: the farmer edits everything here ----------------
class FarmFields(BaseModel):
    user_id: str = "demo-user"
    fields: dict = {}
    prefs: dict = {}


class CropIn(BaseModel):
    user_id: str = "demo-user"
    crop: str
    start: str | None = None
    acres: float | None = None
    label: str = ""


class Answer(BaseModel):
    user_id: str = "demo-user"
    accept: bool


class PlanMark(BaseModel):
    user_id: str = "demo-user"
    status: str
    choice: str | None = None
    moved_to: str | None = None
    note: str = ""


class OwnReminder(BaseModel):
    user_id: str = "demo-user"
    text: str
    date: str


def _iso(d: str | None) -> str | None:
    if not d:
        return None
    try:
        return date.fromisoformat(d).isoformat()
    except ValueError as e:
        raise HTTPException(422, "dates must be YYYY-MM-DD") from e


def _farm_view(user_id: str, lang: str = "en") -> dict:
    data = actions.farm.get(user_id)
    cal = registry.calendar["crops"]
    return {
        **data,
        "field_labels": {k: t(v, lang) for k, v in PROFILE_FIELDS.items()},
        "crop_options": [{"id": k, "name": t(v["name"], lang), "start_label": t(v["start_label"], lang) if v.get("start_label") else None}
                         for k, v in cal.items()],
    }


@app.get("/api/farm")
def get_farm(user_id: str = "demo-user", lang: str = "en"):
    return _farm_view(user_id, lang)


@app.put("/api/farm")
def put_farm(body: FarmFields, lang: str = "en"):
    if body.fields:
        actions.farm.set_fields(body.user_id, body.fields)
    if body.prefs:
        actions.farm.set_prefs(body.user_id, body.prefs)
        for s in sessions.values():
            if s.user_id == body.user_id and body.prefs.get("style") in STYLES:
                s.farming_style = body.prefs["style"]
    return _farm_view(body.user_id, lang)


@app.post("/api/farm/crops")
def add_crop(body: CropIn, lang: str = "en"):
    if body.crop not in registry.calendar["crops"] and not body.label:
        raise HTTPException(422, "unknown crop; give a label for your own crop")
    actions.farm.add_crop(body.user_id, body.crop, _iso(body.start), body.acres, body.label)
    return _farm_view(body.user_id, lang)


@app.put("/api/farm/crops/{crop_id}")
def edit_crop(crop_id: str, body: CropIn, lang: str = "en"):
    actions.farm.update_crop(body.user_id, crop_id, {"crop": body.crop, "start": _iso(body.start),
                                                     "acres": body.acres, "label": body.label})
    return _farm_view(body.user_id, lang)


@app.delete("/api/farm/crops/{crop_id}")
def delete_crop(crop_id: str, user_id: str = "demo-user", lang: str = "en"):
    actions.farm.remove_crop(user_id, crop_id)
    return _farm_view(user_id, lang)


@app.post("/api/farm/suggestions/{sid}")
def answer_suggestion(sid: str, body: Answer, lang: str = "en"):
    actions.farm.answer_suggestion(body.user_id, sid, body.accept)
    return _farm_view(body.user_id, lang)


@app.get("/api/plan")
def get_plan(user_id: str = "demo-user", lang: str = "en"):
    farm = actions.farm.get(user_id)
    plan = build_plan(farm, registry.calendar, lang if lang in config.LANGUAGES else "en",
                      applications=tracker.list(user_id))
    plan["has_crops"] = bool(farm["crops"])
    return plan


@app.post("/api/plan/items/{key:path}")
def mark_item(key: str, body: PlanMark, lang: str = "en"):
    if body.status not in STATUSES:
        raise HTTPException(422, f"status must be one of {STATUSES}")
    actions.farm.set_item(body.user_id, key, body.status, body.choice, _iso(body.moved_to), body.note)
    return get_plan(body.user_id, lang)


@app.post("/api/plan/own")
def add_own(body: OwnReminder, lang: str = "en"):
    if not body.text.strip():
        raise HTTPException(422, "say what to remind you about")
    actions.farm.add_own(body.user_id, body.text.strip()[:200], _iso(body.date))
    return get_plan(body.user_id, lang)


@app.delete("/api/plan/own/{own_id}")
def delete_own(own_id: str, user_id: str = "demo-user", lang: str = "en"):
    actions.farm.remove_own(user_id, own_id)
    return get_plan(user_id, lang)


@app.get("/")
def index():
    return FileResponse(config.WEB_DIR / "index.html")


app.mount("/", StaticFiles(directory=config.WEB_DIR), name="web")
