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

from ..config import LANGUAGES, SARVAM_API_KEY, WISPR_API_KEY, WISPR_API_URL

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


def stt_provider() -> str | None:
    return "wispr" if WISPR_API_KEY else ("sarvam" if SARVAM_API_KEY else None)


def stt_enabled() -> bool:
    return stt_provider() is not None


def tts_enabled() -> bool:
    return bool(SARVAM_API_KEY)


def enabled() -> bool:   # kept for older callers
    return stt_enabled() or tts_enabled()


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
    if WISPR_API_KEY:
        try:
            return await _wispr_transcribe(audio, lang)
        except Exception:
            if not SARVAM_API_KEY:
                raise
    return await _sarvam_transcribe(audio, filename, content_type, lang)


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
