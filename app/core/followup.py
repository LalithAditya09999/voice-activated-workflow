"""Follow-up questions: keep the topic of the conversation and answer from it.

"Tell me about the drip subsidy" -> "how much?" -> "what documents?" -> "tell me more"
should all stay on the drip subsidy. Velan remembers the current topic (a service and its
articles) and answers short follow-ups from that topic first. It only changes topic when the
farmer clearly names a new one, and the screen shows the topic so the farmer can clear it.
"""
from __future__ import annotations

import re

from .domains import Registry, search_tokens
from .forms import t
from .text import normalize, tokens

# what kind of detail a follow-up asks for: words in en / ta / hi / Tanglish / Hinglish,
# and the words to look for in the article
INTENTS = {
    "documents": {
        "words": ["document", "documents", "papers", "proof", "what to bring", "certificate needed", "ஆவணம்", "ஆவணங்கள்",
                  "என்ன கொண்டு", "சான்று", "दस्तावेज", "दस्तावेज़", "कागज", "kagaz", "documents enna", "aavanam"],
        "look_for": "documents aadhaar passbook certificate chitta photo proof",
    },
    "amount": {
        "words": ["how much", "amount", "money", "subsidy percent", "evlo", "evvalavu", "ethana", "paisa", "panam", "rate",
                  "எவ்வளவு", "தொகை", "பணம்", "कितना", "कितनी", "कितने", "राशि", "पैसा", "पैसे"],
        "look_for": "₹ rs rupees percent % subsidy benefit amount per year instalment premium interest",
    },
    "when": {
        "words": ["when", "deadline", "last date", "how long", "how many days", "eppo", "eppodhu", "எப்போது", "எப்போ",
                  "கடைசி தேதி", "எத்தனை நாள்", "कब", "तारीख", "kab", "kitne din"],
        "look_for": "deadline date days within season instalment month last date hours",
    },
    "where": {
        "words": ["where", "apply", "office", "which office", "how to apply", "enga", "engu", "எங்கே", "எங்கு", "விண்ணப்பி",
                  "அலுவலகம்", "कहाँ", "कहां", "आवेदन", "kahan", "dafter", "daftar"],
        "look_for": "apply office portal e-sevai centre bank taluk steps online submit",
    },
    "eligible": {
        "words": ["eligible", "who can", "can i get", "am i", "qualify", "தகுதி", "யாருக்கு", "கிடைக்குமா", "पात्र", "किसे",
                  "kisko", "yaarukku", "kidaikuma"],
        "look_for": "eligible who excluded landholding small marginal age income families",
    },
    "more": {
        "words": ["tell me more", "more", "continue", "next", "and then", "details", "innum", "melum", "மேலும்", "இன்னும்",
                  "விவரம்", "और बताइए", "और बताओ", "aur batao", "aur"],
        "look_for": "",
    },
    "how": {
        "words": ["how", "steps", "process", "eppadi", "epdi", "எப்படி", "कैसे", "kaise"],
        "look_for": "steps how process method apply prepare",
    },
}
ORDER = ["documents", "amount", "when", "where", "eligible", "more", "how"]

# phrases that point back at the current topic ("and fertiliser?", "what about pests?", "athu…")
LINKS = ("and ", "what about", "how about", "also ", "then ", "so ", "athu", "adhu", "idhu", "அது", "இது", "அதுக்கு",
         "அப்போ", "அப்புறம்", "और ", "तो ", "इसमें", "उसमें", "isme", "usme")
STOP = {"what", "about", "and", "the", "for", "how", "can", "get", "will", "need", "tell", "me", "more", "is", "it", "do", "does",
        "of", "to", "a", "an", "in", "on", "my", "this", "that", "with", "also", "then", "so", "give", "should", "which", "put",
        "use", "want", "know", "much", "many", "i", "we", "you", "your", "our", "there", "any", "some", "when", "where", "why"}

S = {
    "about": {"en": "About {title}: ", "ta": "{title} பற்றி: ", "hi": "{title} के बारे में: "},
    "no_detail": {
        "en": "I don't have that detail for {title}. Please confirm at the office.",
        "ta": "{title} பற்றி அந்த விவரம் என்னிடம் இல்லை. அலுவலகத்தில் உறுதி செய்யுங்கள்.",
        "hi": "{title} के लिए यह जानकारी मेरे पास नहीं है। कृपया कार्यालय में पूछें।",
    },
    "apply_hint": {
        "en": "Say yes to start the application.", "ta": "விண்ணப்பம் தொடங்க ‘ஆம்’ என்று சொல்லுங்கள்.",
        "hi": "आवेदन शुरू करने के लिए ‘हाँ’ बोलिए।",
    },
    "kept": {
        "en": "Okay, no application for now. Ask me anything else about {title}.",
        "ta": "சரி, இப்போது விண்ணப்பம் வேண்டாம். {title} பற்றி வேறு எதையும் கேளுங்கள்.",
        "hi": "ठीक है, अभी आवेदन नहीं। {title} के बारे में और कुछ भी पूछिए।",
    },
    "nothing_more": {
        "en": "That's all I have on {title}. Ask about something else, or confirm at the office.",
        "ta": "{title} பற்றி என்னிடம் இருப்பது இவ்வளவுதான். வேறு எதையாவது கேளுங்கள்.",
        "hi": "{title} के बारे में मेरे पास इतना ही है। कुछ और पूछिए।",
    },
}
SUGGEST = {
    "amount": {"en": "How much?", "ta": "எவ்வளவு கிடைக்கும்?", "hi": "कितना मिलेगा?"},
    "documents": {"en": "Documents", "ta": "என்ன ஆவணங்கள்?", "hi": "कौन से दस्तावेज़?"},
    "where": {"en": "Where to apply?", "ta": "எங்கே விண்ணப்பிப்பது?", "hi": "कहाँ आवेदन करें?"},
    "more": {"en": "Tell me more", "ta": "மேலும் சொல்லுங்கள்", "hi": "और बताइए"},
}


def s_(key: str, lang: str, **kw) -> str:
    return t(S[key], lang).format(**kw)


def detect_intent(text: str) -> str | None:
    low = " " + normalize(text).lower() + " "
    toks = set(tokens(text))
    for name in ORDER:
        for w in INTENTS[name]["words"]:
            w_l = w.lower()
            if (" " in w_l or not w_l.isascii()) and w_l in low:
                return name
            if w_l.isascii() and " " not in w_l and w_l in toks:
                return name
    return None


def links_back(text: str) -> bool:
    low = normalize(text).lower().strip()
    return any(low.startswith(p) for p in LINKS)


def plain(md: str) -> str:
    md = re.sub(r"[*_#`|]+", "", md)
    md = re.sub(r"^\s*[-•]\s*", "", md, flags=re.M)
    return " ".join(md.split())


def trim(text: str, limit: int = 360) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("; "), cut.rfind("। "))
    return (cut[: end + 1] if end > 120 else cut.rstrip() + "…").strip()


class FollowUps:
    def __init__(self, reg: Registry):
        self.reg = reg

    # ---------------- topic ----------------
    def set_topic(self, s, title: str, docs: list[str], service: str | None = None) -> None:
        s.topic = {"title": title, "docs": [d for d in docs if d in self.reg.knowledge], "service": service,
                   "shown": [], "hinted": False}
        s.emit("topic", {"title": title})
        self.suggest(s)

    def suggest(self, s) -> None:
        if not s.topic:
            return
        svc = self.reg.services.get(s.topic["service"]) if s.topic["service"] else None
        keys = ["amount", "documents", "where"] if svc and svc.form else ["more"]
        s.emit("suggestions", [{"label": t(SUGGEST[k], s.lang), "say": t(SUGGEST[k], s.lang)} for k in keys])

    # ---------------- is this a follow-up? ----------------
    def wants(self, s, text: str) -> tuple[str, str] | None:
        """(intent, subject) if `text` continues the current topic, else None."""
        if not s.topic:
            return None
        toks = tokens(text)
        named = self.reg._match_service(text)   # a service named in the words as said (no synonyms)
        if named and named.id != s.topic["service"] and not links_back(text):
            return None                          # they asked about something new
        intent = detect_intent(text)
        if intent and len(toks) <= 8:
            return intent, text
        if links_back(text) or len(toks) <= 3:
            subject = self._subject(text)
            if subject and self._section(s, subject, require_match=True):
                return "about", subject
        return None

    def _subject(self, text: str) -> str:
        low = normalize(text).lower()
        for p in LINKS:
            if low.startswith(p):
                low = low[len(p):]
        return " ".join(w for w in tokens(low) if w not in STOP)

    # ---------------- finding the right paragraph in the topic ----------------
    def _section(self, s, query: str, require_match: bool = False, skip_shown: bool = False, pattern: str | None = None):
        q = [w for w in search_tokens(self.reg.expand_query(query)) if len(w) > 1 and w not in STOP]
        own = set(search_tokens(query))   # the farmer's own words count double over added synonyms
        best = None
        for doc_id in s.topic["docs"]:
            for i, (text, tf) in enumerate(self.reg._sections.get(doc_id, [])):
                key = f"{doc_id}:{i}"
                if skip_shown and key in s.topic["shown"]:
                    continue
                hits = {w: self._hits(tf, w) for w in q}
                matched = [w for w, h in hits.items() if h]
                score = sum(self.reg._idf.get(w, 1.0) * min(hits[w], 2) * (2 if w in own else 1) for w in matched) / (1 + 0.002 * len(text))
                if pattern:   # e.g. amounts: a paragraph with ₹ or % answers "how much?"
                    score += min(len(re.findall(pattern, text)), 4) * 1.5
                if require_match and not matched:
                    continue
                if score > 0 and (best is None or score > best[0]):
                    best = (score, key, text)
        return best

    def _from_relevant_line(self, text: str, focus: str) -> str:
        """Long paragraphs: start at the first line or sentence that mentions what was asked."""
        if not focus:
            return text
        own = {w for w in search_tokens(focus) if len(w) > 2 and w not in STOP}
        added = {w for w in search_tokens(self.reg.expand_query(focus)) if len(w) > 2 and w not in STOP}
        pieces = [p for p in re.split(r"\n+|(?<=[.;])\s+", text) if p.strip()]
        for want in (own, added):   # a line with the farmer's own word first, then one with a synonym
            for i, piece in enumerate(pieces):
                words = set(search_tokens(piece))
                if any(w in words or self._same_word(w, words) for w in want) \
                        or re.search(r"₹|\d\s?%", piece) and "₹" in focus:
                    return " ".join(pieces[i:])
        return text

    @staticmethod
    def _same_word(w: str, words) -> bool:
        """pests ~ pest ~ pesticide; fertiliser ~ fertilisers (English only)."""
        if not w.isascii():
            return False
        base = w[:-1] if w.endswith("s") else w
        return len(base) >= 4 and any(x == base or x.startswith(base) for x in words)

    @staticmethod
    def _hits(tf, w: str) -> float:
        """Exact word, or the same word with/without a plural 's', or a shared 5-letter start (pests ~ pest)."""
        if tf.get(w):
            return tf[w]
        if w.isascii() and len(w) >= 4:
            alt = w[:-1] if w.endswith("s") else w + "s"
            if tf.get(alt):
                return tf[alt]
            return 0.5 * sum(c for k, c in tf.items() if k.startswith(w[:5])) if len(w) >= 5 else 0
        return 0

    def _next_unshown(self, s):
        for doc_id in s.topic["docs"]:
            for i, (text, _tf) in enumerate(self.reg._sections.get(doc_id, [])):
                key = f"{doc_id}:{i}"
                if key not in s.topic["shown"]:
                    return key, text
        return None

    def _fact(self, s, intent: str) -> str | None:
        """A short checked answer in the farmer's language (domains/*/facts.json)."""
        for doc_id in s.topic["docs"]:
            entry = self.reg.facts.get(doc_id, {}).get(intent)
            if entry:
                return t(entry, s.lang)
        return None

    def _localized_fact(self, s, pattern: str) -> str | None:
        """A summary sentence in the farmer's language that carries the fact (₹, %, a number)."""
        for doc_id in s.topic["docs"]:
            summary = self.reg.knowledge[doc_id].summary
            text = summary.get(s.lang) if isinstance(summary, dict) else None
            if not text:
                continue
            for sent in re.split(r"(?<=[.!?।])\s+", text):
                if re.search(pattern, sent):
                    return sent.strip()
        return None

    # ---------------- answering ----------------
    def answer(self, s, intent: str, subject: str, actions) -> str:
        topic, lang = s.topic, s.lang
        svc = self.reg.services.get(topic["service"]) if topic["service"] else None
        info = actions.explain_service(s, svc.id) if svc and svc.form else None
        s.events = [e for e in s.events if e["type"] != "documents"]   # explain_service's side effects aren't wanted here
        body = None
        fact = self._fact(s, intent)
        if fact and not (intent in ("documents", "where") and info and info.get("documents" if intent == "documents" else "submit_to")):
            body = fact
        elif intent == "documents" and info and info["documents"]:
            body = ", ".join(info["documents"]) + "."
            s.emit("documents", {"sentence": body, "items": info["documents"]})
        elif intent == "where" and info and info["submit_to"]:
            body = info["submit_to"]
        elif intent == "when" and info and info["deadline_note"]:
            body = info["deadline_note"]
        elif intent == "amount" and lang != "en":
            body = self._localized_fact(s, r"₹|%")   # a real amount, not just any number ("60 years")
        if body is None:
            if intent == "more":
                found = self._next_unshown(s)
                if not found:
                    return s_("nothing_more", lang, title=topic["title"])
                key, text = found
            else:
                query = subject if intent == "about" else f"{INTENTS[intent]['look_for']} {subject}"
                hit = self._section(s, query, pattern=r"₹|\d\s?%|\bRs\b" if intent == "amount" else None)
                if not hit and intent == "amount":
                    fact = self._localized_fact(s, r"₹|%")
                    if fact:
                        hit = (0, None, fact)
                if not hit:
                    return s_("no_detail", lang, title=topic["title"])
                _score, key, text = hit
            if key:
                topic["shown"].append(key)
            focus = subject if intent == "about" else (INTENTS[intent]["look_for"] if intent != "more" else "")
            body = trim(plain(self._from_relevant_line(text, focus)))
        reply = s_("about", lang, title=topic["title"]) + body
        if svc and svc.form:
            s.pending_service = svc.id          # "yes" still starts the application
            if not topic["hinted"]:
                reply += " " + s_("apply_hint", lang)
                topic["hinted"] = True
        s.emit("topic", {"title": topic["title"]})
        self.suggest(s)
        return reply
