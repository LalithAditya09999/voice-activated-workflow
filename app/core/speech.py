"""Optional server-side speech.

Speech-to-text, in order of preference:
  1. Wispr Flow (WISPR_API_KEY): formats speech the way people mean it and accepts a dictionary of
     names (schemes, places, documents) so "PM-KISAN", "adangal" or "Cumbum" come out right.
  2. Sarvam AI (SARVAM_API_KEY): Indian-language speech-to-text.
  3. Neither: the browser's own recognition (Chrome on Android handles ta-IN / hi-IN well).
Text-to-speech: Sarvam AI voices if set, otherwise the browser's voices.

Endpoint shapes follow Sarvam's public REST docs; check https://docs.sarvam.ai if the
models or field names have changed (they're isolated here so that's a one-file fix).
"""
from __future__ import annotations

import base64
import json
import os

import httpx2 as httpx

import asyncio
import logging

from . import bhashini
from ..config import LANGUAGES, SARVAM_API_KEY, SARVAM_VOICE, SPEECH_SECONDS, WISPR_API_KEY, WISPR_API_URL

log = logging.getLogger("velan.speech")

BASE = "https://api.sarvam.ai"
STT_MODEL = "saaras:v4"         # Sarvam speech-to-text (docs.sarvam.ai, Dec 2026)
TTS_MODEL = "bulbul:v3"         # Sarvam text-to-speech
TTS_SPEAKER = os.environ.get("VELAN_TTS_SPEAKER", "kavitha")


# words Velan's users say that a general speech model often gets wrong
DICTIONARY = [
    "Velan", "PM-KISAN", "PMFBY", "PM-KUSUM", "PMKSY", "Kisan Credit Card", "KCC", "e-KYC", "AgriStack", "Farmer ID",
    "Aadhaar", "patta", "chitta", "adangal", "VAO", "e-Sevai", "TNPDS", "Uzhavan", "TNAU", "Nammalvar", "jeevamirtham",
    "panchagavya", "Theni", "Madurai", "Cumbum", "Bodinayakanur", "Periyakulam", "Usilampatti", "Melur", "samba", "kuruvai",
    "thaladi", "navarai", "coconut", "banana", "paddy", "drip", "sprinkler",
]


def _listeners() -> list[str]:
    """Speech-to-text services in order of preference; each later one is the fallback for the one before."""
    order = []
    if WISPR_API_KEY:
        order.append("wispr")
    if SARVAM_API_KEY:
        order.append("sarvam")
    if bhashini.enabled():
        order.append("bhashini")
    return order


def _voices() -> list[str]:
    """Text-to-speech services in order. Sarvam voices cost about ₹1 a reply, so only with VELAN_SARVAM_VOICE;
    Bhashini is free. With neither, the phone's own voice speaks."""
    order = []
    if SARVAM_API_KEY and SARVAM_VOICE:
        order.append("sarvam")
    if bhashini.enabled():
        order.append("bhashini")
    return order


def stt_provider() -> str | None:
    listeners = _listeners()
    return listeners[0] if listeners else None


def stt_enabled() -> bool:
    return stt_provider() is not None


def tts_enabled() -> bool:
    return bool(_voices())


def enabled() -> bool:   # kept for older callers
    return stt_enabled() or tts_enabled()


async def _first_that_works(attempts: list[tuple[str, object]]):
    """Try each service for at most SPEECH_SECONDS; a slow or failing one hands over to the next."""
    last: Exception | None = None
    for name, make_call in attempts:
        try:
            return await asyncio.wait_for(make_call(), timeout=SPEECH_SECONDS)
        except Exception as e:   # includes asyncio.TimeoutError
            log.warning("speech service %s failed or too slow (%s); trying the next", name, type(e).__name__)
            last = e
    raise last or RuntimeError("no speech service configured")


def wispr_request(wav_16k: bytes, lang: str | None) -> dict:
    """Request body for Wispr Flow's REST API (api-docs.wisprflow.ai, "REST with API key auth")."""
    language = [lang] if lang in LANGUAGES else []
    return {
        "audio": base64.b64encode(wav_16k).decode("ascii"),
        "language": language,   # one code forces that language; empty = auto-detect
        "context": {"app": {"type": "other"}, "dictionary_context": DICTIONARY},
        # legacy field some API versions still require; ignored when "context" is present
        "properties": {"language": lang if lang in LANGUAGES else "en", "app_type": "other", "dictionary": DICTIONARY},
    }


async def _wispr_transcribe(wav_16k: bytes, lang: str | None) -> dict:
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(WISPR_API_URL, headers={"Authorization": f"Bearer {WISPR_API_KEY}"},
                              json=wispr_request(wav_16k, lang))
        r.raise_for_status()
        body = r.json()
    return {"text": body.get("text", ""), "language": body.get("detected_language"), "provider": "wispr"}


def _headers() -> dict:
    return {"api-subscription-key": SARVAM_API_KEY}


async def transcribe(audio: bytes, filename: str, content_type: str, lang: str | None) -> dict:
    """The browser sends 16 kHz mono WAV (converted on the phone), which every provider accepts."""
    calls = {
        "wispr": lambda: _wispr_transcribe(audio, lang),
        "sarvam": lambda: _sarvam_transcribe(audio, filename, content_type, lang),
        "bhashini": lambda: bhashini.transcribe(audio, lang if lang in LANGUAGES else "ta"),
    }
    return await _first_that_works([(name, calls[name]) for name in _listeners()])


async def _sarvam_transcribe(audio: bytes, filename: str, content_type: str, lang: str | None) -> dict:
    data = {"model": STT_MODEL, "mode": "transcribe",
            "language_code": LANGUAGES[lang]["bcp47"] if lang in LANGUAGES else "unknown",
            # scheme, place and document names a general model mishears (Saaras v4 keyterms, max 50)
            "keyterms": json.dumps(DICTIONARY[:50], ensure_ascii=False)}
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(f"{BASE}/speech-to-text", headers=_headers(), data=data,
                              files={"file": (filename, audio, content_type)})
        r.raise_for_status()
        body = r.json()
    return {"text": body.get("transcript", ""), "language": body.get("language_code"), "provider": "sarvam"}


async def synthesize(text: str, lang: str) -> bytes:
    calls = {"sarvam": lambda: _sarvam_synthesize(text, lang), "bhashini": lambda: bhashini.synthesize(text, lang)}
    return await _first_that_works([(name, calls[name]) for name in _voices()])


async def _sarvam_synthesize(text: str, lang: str) -> bytes:
    payload = {
        "text": text[:1500],
        "target_language_code": LANGUAGES.get(lang, LANGUAGES["en"])["bcp47"],
        "model": TTS_MODEL,
        "speaker": TTS_SPEAKER,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(f"{BASE}/text-to-speech", headers=_headers(), json=payload)
        r.raise_for_status()
        audios = r.json().get("audios", [])
    return base64.b64decode(audios[0]) if audios else b""
