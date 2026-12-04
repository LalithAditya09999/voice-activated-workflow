"""Sarvam-powered agent: natural Tamil / Hindi / English conversation, grounded in Velan's own tools.

Uses Sarvam's chat API (sarvam-105b-conversations by default, tuned for real-time dialogue) with the
same tools and instructions as the Claude agent: the model talks, Velan's checked articles, forms and
My farm supply the facts. Docs: https://docs.sarvam.ai/api/token-factory/chat-completions
"""
from __future__ import annotations

import json
import logging
import math
import re
import time

from sarvamai import SarvamAI

from .actions import Actions, Session
from .claude_agent import LANG_NAMES, TOOLS, ClaudeAgent
from .text import tokens

log = logging.getLogger("velan.sarvam")

EXTRA = """
Answering style for speech:
- Plain sentences only. No markdown, no bullet symbols, no headings, no asterisks.
- Use the exact facts the tools return (amounts, dates, steps). If a search result has practical_steps, say those
  steps in order, briefly. If it has short_answers in the user's language, prefer that wording.
- For a follow-up question ("how much?", "what documents?", "எவ்வளவு?"), answer about the scheme or crop being
  discussed; don't change topic unless the user does.
- If a farming question depends on the crop and none is known, ask which crop (one short question).

Getting facts right:
- When the user reports a problem (money or an instalment not received, a pension stopped, an application
  stuck, a pest or disease, yellow leaves), call search_knowledge FIRST and give its practical_steps. Do not
  offer to start an application for these unless the user asks to apply.
- list_applications only shows applications prepared inside Velan. It says nothing about government records:
  never tell the user they are not registered for a scheme, or that something is or isn't the cause, from it.
- Never state a cause, amount, date, dose, phone number or name that is not in the tool results. Keep crop,
  plant, scheme and medicine names exactly as the tools give them; if you are not sure of the name in the
  user's language, use the English name.
- Ask at most one question in a reply, and only when you need the answer to help. Otherwise just answer.
"""

# OpenAI-style function definitions from the Claude tool list (same names and arguments)
FUNCTIONS = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                               "parameters": t["input_schema"]}} for t in TOOLS]


def _speakable(text: str) -> str:
    text = re.sub(r"[*_#`]+", "", text or "")
    text = re.sub(r"^\s*[-•]\s*", "", text, flags=re.M)
    return " ".join(text.split())


class SarvamAgent(ClaudeAgent):
    """Reuses ClaudeAgent's system prompt and tool dispatch; only the model call differs."""
    name = "sarvam"
    MAX_STEPS = 8
    HISTORY = 30   # messages kept per conversation (older turns are dropped at a user turn)

    def __init__(self, actions: Actions, model: str, api_key: str, client: SarvamAI | None = None,
                 answer_seconds: float = 8.0):
        super().__init__(actions, model, client=object())   # the Anthropic client is never used here
        self.client = client or SarvamAI(api_subscription_key=api_key, timeout=40)
        self.system = self.system + EXTRA
        # a farmer shouldn't wait long: past this, the turn is answered by the offline assistant instead
        self.answer_seconds = answer_seconds

    def _call(self, messages: list[dict], seconds_left: float | None = None):
        extra = {} if self.model.endswith("conversations") else {"reasoning_effort": None}   # thinking off: faster replies
        if seconds_left is not None:
            extra["request_options"] = {"timeout_in_seconds": max(1, math.ceil(seconds_left)), "max_retries": 0}
        return self.client.chat.completions(model=self.model, messages=messages, tools=FUNCTIONS, tool_choice="auto",
                                            temperature=0.4, max_tokens=900, **extra)

    def _trim(self, history: list[dict]) -> list[dict]:
        if len(history) <= self.HISTORY:
            return history
        cut = history[-self.HISTORY:]
        while cut and cut[0]["role"] != "user":   # never start in the middle of a tool exchange
            cut = cut[1:]
        return cut

    def _notes(self, s: Session, text: str) -> str:
        """Velan's own checked facts for this turn, looked up before the model answers, so a reply never
        rests on the model's memory alone. Short follow-ups ("how much?") are searched with the last question."""
        if s.form:
            return ""
        query = text
        if len(tokens(text)) <= 4 and getattr(s, "last_query", ""):
            query = f"{s.last_query} {text}"
        else:
            s.last_query = text
        found = self.a.search_knowledge(s, query, k=2)
        notes = {}
        if found.get("practical_steps"):
            notes["practical_steps"] = found["practical_steps"]
        notes["articles"] = [{"title": r["title"], "summary": r["summary"], "short_answers": r["short_answers"],
                              "detail": (r["best_passage"] or "")[:700]} for r in found["results"]]
        return ("\n[Velan's checked notes for this question. Answer from these; if they don't cover it, say you're "
                "not sure and suggest the agriculture office. They may be off-topic if the user changed the subject.]\n"
                + json.dumps(notes, ensure_ascii=False))

    def respond(self, s: Session, text: str) -> str:
        note = f"[User language: {LANG_NAMES.get(s.lang, 'English')}. Reply in that language.] [Farming advice preference: {s.farming_style}]"
        if s.form:
            st = self.a.form_status(s)
            note += f" [Active form: {st['form_id']}; next field: {st['next_field']['id'] if st['next_field'] else 'none — ready for read-back'}]"
        before = list(s.messages)   # if this turn fails or times out, forget only this turn, not the conversation
        try:
            return self._turn(s, note, text)
        except Exception:
            s.messages = before
            raise

    def _turn(self, s: Session, note: str, text: str) -> str:
        s.messages = self._trim(s.messages + [{"role": "user", "content": f"{note}\n{text}{self._notes(s, text)}"}])

        started = time.monotonic()
        for _ in range(self.MAX_STEPS):
            left = self.answer_seconds - (time.monotonic() - started)
            if left < 0.5:
                raise TimeoutError(f"no answer within {self.answer_seconds:.0f}s")
            response = self._call([{"role": "system", "content": self.system}] + s.messages, left)
            msg = response.choices[0].message
            calls = msg.tool_calls or []
            if not calls:
                reply = _speakable(msg.content)
                s.messages.append({"role": "assistant", "content": reply})
                return reply or "Sorry, could you say that again?"
            s.messages.append({"role": "assistant", "content": msg.content or "",
                               "tool_calls": [{"id": c.id, "type": "function",
                                               "function": {"name": c.function.name, "arguments": c.function.arguments}}
                                              for c in calls]})
            for c in calls:
                try:
                    args = json.loads(c.function.arguments or "{}")
                    out = self._run_tool(s, c.function.name, args)
                except Exception as e:   # report the failure to the model instead of crashing the turn
                    log.exception("tool %s failed", c.function.name)
                    out = {"error": str(e)}
                s.messages.append({"role": "tool", "tool_call_id": c.id,
                                   "content": json.dumps(out, ensure_ascii=False, default=str)})
        return "Sorry, that took too long. Could you say it again?"
