"""Bhashini (Government of India) speech: the fallback for listening and speaking.

Bhashini offers speech-to-text, translation and text-to-speech (no chat model). Velan uses it when the
first-choice speech service is slow or fails. Two steps, per the official docs
(https://dibd-bhashini.gitbook.io/bhashini-apis):
  1. Pipeline Config Call (meity-auth.ulcacontrib.org) with userID + ulcaApiKey + pipelineId: returns the
     serviceId for the task and language, the compute URL and the inference key.
  2. Pipeline Compute Call to that URL with the inference key.
Credentials come from dashboard.bhashini.co.in after the account is approved:
BHASHINI_USER_ID, BHASHINI_API_KEY (the ulcaApiKey) and BHASHINI_PIPELINE_ID.
"""
from __future__ import annotations

import base64

import httpx2 as httpx

from ..config import BHASHINI_API_KEY, BHASHINI_PIPELINE_ID, BHASHINI_USER_ID

CONFIG_URL = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline"
_cache: dict[tuple[str, str], dict] = {}   # (task, language) -> service, url and key from the config call


def enabled() -> bool:
    return bool(BHASHINI_USER_ID and BHASHINI_API_KEY and BHASHINI_PIPELINE_ID)


async def _config(client: httpx.AsyncClient, task: str, lang: str) -> dict:
    if (task, lang) in _cache:
        return _cache[(task, lang)]
    r = await client.post(CONFIG_URL, headers={"userID": BHASHINI_USER_ID, "ulcaApiKey": BHASHINI_API_KEY},
                          json={"pipelineTasks": [{"taskType": task, "config": {"language": {"sourceLanguage": lang}}}],
                                "pipelineRequestConfig": {"pipelineId": BHASHINI_PIPELINE_ID}})
    r.raise_for_status()
    body = r.json()
    endpoint = body["pipelineInferenceAPIEndPoint"]
    services = body["pipelineResponseConfig"][0]["config"]
    service = next((c for c in services if c["language"]["sourceLanguage"] == lang), services[0])
    found = {"url": endpoint["callbackUrl"], "auth_name": endpoint["inferenceApiKey"]["name"],
             "auth_value": endpoint["inferenceApiKey"]["value"], "service_id": service["serviceId"]}
    _cache[(task, lang)] = found
    return found


async def _compute(client: httpx.AsyncClient, cfg: dict, task: dict, data: dict) -> dict:
    r = await client.post(cfg["url"], headers={cfg["auth_name"]: cfg["auth_value"]},
                          json={"pipelineTasks": [task], "inputData": data})
    r.raise_for_status()
    return r.json()["pipelineResponse"][0]


async def transcribe(wav_16k: bytes, lang: str, timeout: float = 15) -> dict:
    async with httpx.AsyncClient(timeout=timeout) as client:
        cfg = await _config(client, "asr", lang)
        out = await _compute(client, cfg, {
            "taskType": "asr",
            "config": {"language": {"sourceLanguage": lang}, "serviceId": cfg["service_id"],
                       "audioFormat": "wav", "samplingRate": 16000},
        }, {"audio": [{"audioContent": base64.b64encode(wav_16k).decode("ascii")}]})
    return {"text": (out.get("output") or [{}])[0].get("source", ""), "language": lang, "provider": "bhashini"}


async def synthesize(text: str, lang: str, timeout: float = 15) -> bytes:
    async with httpx.AsyncClient(timeout=timeout) as client:
        cfg = await _config(client, "tts", lang)
        out = await _compute(client, cfg, {
            "taskType": "tts",
            "config": {"language": {"sourceLanguage": lang}, "serviceId": cfg["service_id"], "gender": "female",
                       "samplingRate": 22050},
        }, {"input": [{"source": text[:1500]}]})
    audio = (out.get("audio") or [{}])[0].get("audioContent")
    return base64.b64decode(audio) if audio else b""
