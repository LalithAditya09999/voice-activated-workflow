"""Rule-based agent: works with no API key and no internet.

It's deliberately simple (keyword routing + form filling one field at a time), but it
exercises the same Actions as the Claude agent, so the demo never dies on bad Wi-Fi.
"""
from __future__ import annotations

from .actions import Actions, Session
from .forms import FieldError, coerce, display_value, t
from .actions import spoken_digits
from . import clarify, howto
from .followup import FollowUps
from .followup import s_ as fs_
from .text import first_number, is_cancel, is_no, is_yes, normalize, tokens

S = {
    "greeting": {
        "en": "Hello! I'm Velan, your helper. Tell me what you need — a subsidy, insurance, a certificate, or farming advice.",
        "ta": "வணக்கம்! நான் வேலன், உங்கள் உதவியாளர். உங்களுக்கு என்ன வேண்டும் என்று சொல்லுங்கள் — மானியம், காப்பீடு, சான்றிதழ், அல்லது விவசாய ஆலோசனை.",
        "hi": "नमस्ते! मैं वेलन हूँ, आपका सहायक। बताइए आपको क्या चाहिए — सब्सिडी, बीमा, प्रमाणपत्र, या खेती की सलाह।",
    },
    "offer_form": {
        "en": "Shall I fill the application with you now? It takes about {n} questions.",
        "ta": "இப்போதே விண்ணப்பத்தை உங்களுடன் நிரப்பலாமா? சுமார் {n} கேள்விகள்.",
        "hi": "क्या मैं अभी आपके साथ आवेदन भरूँ? लगभग {n} सवाल होंगे।",
    },
    "documents": {"en": "Documents needed: {docs}.", "ta": "தேவையான ஆவணங்கள்: {docs}.", "hi": "ज़रूरी दस्तावेज़: {docs}।"},
    "starting": {"en": "Let's start: {title}.", "ta": "தொடங்கலாம்: {title}.", "hi": "शुरू करते हैं: {title}।"},
    "readback": {
        "en": "Let me read it back. {items}. Is everything correct?",
        "ta": "சரிபார்க்கிறேன். {items}. எல்லாம் சரியா?",
        "hi": "मैं पढ़कर सुनाता हूँ। {items}। क्या सब सही है?",
    },
    "which_wrong": {
        "en": "Which detail should I change? Say its name, like 'phone' or 'village'.",
        "ta": "எந்த விவரத்தை மாற்ற வேண்டும்? அதன் பெயரைச் சொல்லுங்கள், உதா. 'மொபைல்' அல்லது 'கிராமம்'.",
        "hi": "कौन सी जानकारी बदलनी है? उसका नाम बताइए, जैसे 'मोबाइल' या 'गाँव'।",
    },
    "submitted": {
        "en": "Done! Your reference number is {id}. Take the printed form and documents to {to}. I'll remind you to follow up on {date}.",
        "ta": "முடிந்தது! உங்கள் குறிப்பு எண் {id}. அச்சிட்ட படிவத்தையும் ஆவணங்களையும் {to} கொண்டு செல்லுங்கள். {date} அன்று நினைவூட்டுகிறேன்.",
        "hi": "हो गया! आपका संदर्भ नंबर {id} है। छपा हुआ फ़ॉर्म और दस्तावेज़ {to} ले जाइए। मैं {date} को याद दिलाऊँगा।",
    },
    "cancelled": {"en": "Okay, I've stopped. What else can I help with?", "ta": "சரி, நிறுத்திவிட்டேன். வேறு என்ன உதவி வேண்டும்?", "hi": "ठीक है, रोक दिया। और क्या मदद करूँ?"},
    "not_found": {
        "en": "I'm not sure about that yet. You can ask about drip irrigation, solar pumps, PM-KISAN, crop insurance, seeds, or certificates. Please also confirm at your nearest agriculture office.",
        "ta": "இது பற்றி எனக்கு உறுதியாகத் தெரியவில்லை. சொட்டு நீர் பாசனம், சூரிய பம்ப், பிஎம்-கிசான், பயிர் காப்பீடு, விதைகள், சான்றிதழ்கள் பற்றிக் கேட்கலாம். அருகிலுள்ள வேளாண் அலுவலகத்திலும் உறுதி செய்யுங்கள்.",
        "hi": "इसके बारे में मुझे पक्का नहीं पता। आप ड्रिप सिंचाई, सोलर पंप, पीएम-किसान, फसल बीमा, बीज या प्रमाणपत्र के बारे में पूछ सकते हैं। नज़दीकी कृषि कार्यालय में भी पुष्टि करें।",
    },
    "elig_intro": {
        "en": "I'll ask a few quick questions and find every scheme you can claim.",
        "ta": "சில கேள்விகள் கேட்டு, நீங்கள் பெறக்கூடிய எல்லாத் திட்டங்களையும் கண்டுபிடிக்கிறேன்.",
        "hi": "मैं कुछ छोटे सवाल पूछकर वो सारी योजनाएँ ढूँढूँगा जिनका आप लाभ ले सकते हैं।",
    },
    "elig_result": {
        "en": "You are likely eligible for: {yes}.", "ta": "நீங்கள் பெறக்கூடியவை: {yes}.", "hi": "आप इनके लिए पात्र हो सकते हैं: {yes}।",
    },
    "elig_maybe": {
        "en": "Need more details for: {maybe}.", "ta": "மேலும் விவரம் தேவை: {maybe}.", "hi": "इनके लिए और जानकारी चाहिए: {maybe}।",
    },
    "elig_none": {
        "en": "I couldn't find a scheme that fits yet.", "ta": "பொருந்தும் திட்டம் இன்னும் கிடைக்கவில்லை.", "hi": "अभी कोई उपयुक्त योजना नहीं मिली।",
    },
    "elig_next": {
        "en": "Say the scheme name to start its application.", "ta": "விண்ணப்பிக்க திட்டத்தின் பெயரைச் சொல்லுங்கள்.", "hi": "आवेदन शुरू करने के लिए योजना का नाम बोलिए।",
    },
    "also": {"en": "I can also explain: {topics}.", "ta": "இவற்றையும் விளக்க முடியும்: {topics}.", "hi": "मैं ये भी बता सकता हूँ: {topics}।"},
    "confirm_digits": {"en": "I heard {digits}. Is that right?", "ta": "நான் கேட்டது: {digits}. சரியா?", "hi": "मैंने सुना: {digits}। सही है?"},
    "heard_nothing": {"en": "Sorry, I didn't catch that. Please say it again.", "ta": "மன்னிக்கவும், சரியாகக் கேட்கவில்லை. மீண்டும் சொல்லுங்கள்.", "hi": "माफ़ कीजिए, ठीक से सुनाई नहीं दिया। फिर से बोलिए।"},
    "noted": {"en": "I've noted: {items}.", "ta": "குறித்துக்கொண்டேன்: {items}.", "hi": "मैंने नोट किया: {items}।"},
    "apps": {"en": "Your applications: {list}.", "ta": "உங்கள் விண்ணப்பங்கள்: {list}.", "hi": "आपके आवेदन: {list}।"},
    "no_apps": {"en": "You have no applications yet.", "ta": "இன்னும் விண்ணப்பம் எதுவும் இல்லை.", "hi": "अभी कोई आवेदन नहीं है।"},
    "verify": {
        "en": "(Please verify current rules at the office.)", "ta": "(தற்போதைய விதிகளை அலுவலகத்தில் உறுதி செய்யுங்கள்.)", "hi": "(मौजूदा नियम कार्यालय में ज़रूर जाँचें।)",
    },
    "plan_none": {
        "en": "Nothing is planned yet. Add your crops and their dates in My farm, and I'll suggest what is coming up. You can change or turn off anything.",
        "ta": "இன்னும் திட்டம் இல்லை. 'என் பண்ணை'யில் உங்கள் பயிர்களையும் தேதிகளையும் சேர்த்தால், வரவிருக்கும் வேலைகளைப் பரிந்துரைக்கிறேன். எதையும் நீங்கள் மாற்றலாம் அல்லது நிறுத்தலாம்.",
        "hi": "अभी कोई योजना नहीं है। 'मेरा खेत' में अपनी फसलें और तारीखें जोड़िए, मैं आने वाले काम सुझाऊँगा। आप कुछ भी बदल या बंद कर सकते हैं।",
    },
    "plan_empty": {
        "en": "Nothing due in the next three weeks. You can add your own reminder in This week.",
        "ta": "அடுத்த மூன்று வாரத்தில் எதுவும் இல்லை. 'இந்த வாரம்' பகுதியில் உங்கள் சொந்த நினைவூட்டலைச் சேர்க்கலாம்.",
        "hi": "अगले तीन हफ़्ते में कुछ नहीं है। 'इस हफ़्ते' में अपना याद-पत्र जोड़ सकते हैं।",
    },
    "plan_head": {
        "en": "Coming up: {n} suggestions. First, {crop}{text}",
        "ta": "வரவிருப்பவை: {n} பரிந்துரைகள். முதலில், {crop}{text}",
        "hi": "आगे: {n} सुझाव। पहला, {crop}{text}",
    },
    "plan_call": {
        "en": "That one is your call: {options}. I'll note whatever you choose.",
        "ta": "இது உங்கள் முடிவு: {options}. நீங்கள் எதைத் தேர்ந்தாலும் குறித்துக்கொள்கிறேன்.",
        "hi": "यह आपका फ़ैसला है: {options}। आप जो चुनेंगे, मैं नोट कर लूँगा।",
    },
    "plan_tail": {
        "en": "These are only suggestions. Mark each one done, later, or not for me.",
        "ta": "இவை பரிந்துரைகள் மட்டுமே. ஒவ்வொன்றையும் முடிந்தது, பிறகு, அல்லது எனக்கு வேண்டாம் எனக் குறியுங்கள்.",
        "hi": "ये बस सुझाव हैं। हर एक को हो गया, बाद में, या मेरे लिए नहीं चुनिए।",
    },
}

PLAN_WORDS = {
    "week", "plan", "reminder", "reminders", "todo", "upcoming",
    "வாரம்", "வாரத்", "நினைவூட்டல்", "நினைவூட்டல்கள்", "வேலைகள்",
    "हफ्ते", "हफ़्ते", "सप्ताह", "रिमाइंडर",
}
OR = {"en": " or ", "ta": " அல்லது ", "hi": " या "}

ELIGIBILITY_WORDS = {
    "eligible", "eligibility", "schemes", "scheme", "benefits", "benefit", "entitled", "claim",
    "yojana", "yojna", "योजना", "योजनाएं", "योजनाएँ", "पात्र", "लाभ",
    "திட்டம்", "திட்டங்கள்", "தகுதி", "பலன்", "சலுகை",
}
TRACK_WORDS = {
    "status", "track", "application", "applications", "reference",
    "स्थिति", "आवेदन", "ஸ்டேட்டஸ்", "நிலை", "விண்ணப்பம்", "விண்ணப்பங்கள்",
}
SEP = {"en": "; ", "ta": "; ", "hi": "; "}
DETAIL_WORDS = {"much", "amount", "documents", "document", "papers", "when", "where", "how", "rate", "fee", "limit", "deadline"}


def plain(md: str) -> str:
    """Markdown paragraph -> one spoken line."""
    import re
    md = re.sub(r"[*_#`|]+", "", md)
    md = re.sub(r"^\s*[-•]\s*", "", md, flags=re.M)
    return " ".join(md.split())


def s_(key: str, lang: str, **kw) -> str:
    return t(S[key], lang).format(**kw)


class OfflineAgent:
    name = "offline"

    def __init__(self, actions: Actions):
        self.a = actions
        self.f = FollowUps(actions.reg)

    def respond(self, s: Session, text: str) -> str:
        lang = s.lang
        if not text.strip():
            return s_("greeting", lang)
        if not tokens(text):  # noise, coughs, punctuation only
            return s_("heard_nothing", lang)

        if s.form:
            return self._continue_form(s, text)

        # yes/no to a pending "shall I fill the form?"
        if s.pending_service:
            svc = self.a.reg.services[s.pending_service]
            if is_yes(text):
                return self._begin_form(s, svc.form)
            if is_no(text):
                s.pending_service = None
                # "no" means "not the form", not "forget what we were talking about"
                return fs_("kept", lang, title=s.topic["title"]) if s.topic else s_("cancelled", lang)
            s.pending_service = None  # they moved on; treat as a new request

        # "how much?", "what documents?", "and for coconut?": answer from the current topic
        follow = self.f.wants(s, text) if not s.pending_crop_question else None
        if follow:
            return self.f.answer(s, *follow, self.a)

        # a crop-specific question that names no crop: use the topic's or the farmer's crop, or ask
        if s.pending_crop_question:
            original, s.pending_crop_question = s.pending_crop_question, ""
            crop = clarify.crop_named(text)
            if crop and crop != "other":
                return self._crop_answer(s, crop, original)
            if crop or len(tokens(text)) <= 3:
                text = f"{original} {text}"
        elif clarify.needs_crop(text):
            crop = clarify.topic_crop(s.topic) or self._only_farm_crop(s)
            if crop:
                return self._crop_answer(s, crop, text)
            s.pending_crop_question = text
            s.emit("suggestions", self._crop_choices(s))
            return clarify.s_("which_crop", lang)
        return self._route(s, text)

    def _howto(self, s: Session, card: dict) -> str:
        """A practical answer: one sentence and numbered steps, shown as a checklist."""
        lead, spoken, steps = howto.render(card, s.lang)
        doc = self.a.reg.knowledge[card["doc"]]
        svc = next((x for x in self.a.reg.services.values() if card["doc"] in x.knowledge), None)
        title = t(svc.title, s.lang) if svc else doc.title
        s.emit("steps", {"lead": lead, "spoken": spoken, "items": steps})   # steps first, then "you can also ask"
        self.f.set_topic(s, title, [card["doc"]], None)
        s.emit("sources", [{"id": doc.id, "title": doc.title, "source": doc.source, "verified": doc.verified}])
        return f"{lead} {spoken}"

    def _crop_answer(self, s: Session, crop: str, question: str) -> str:
        """Answer a crop question from that crop's own guide: the matching paragraph, or the guide's summary."""
        card = howto.match(self.a.reg.howto, f"{question} {crop}")
        if card:
            return self._howto(s, card)
        docs = [d for d, c in clarify.DOC_CROP.items() if c == crop and d in self.a.reg.knowledge]
        label = clarify.crop_label(self.a.reg.calendar, crop, s.lang)
        if not docs:
            return self._route(s, f"{question} {crop}")
        self.f.set_topic(s, label, docs)
        subject = self.f._subject(question)
        if s.lang == "en" and self.f._section(s, subject, require_match=True):
            return self.f.answer(s, "about", subject, self.a).replace(f"About {label}: ", clarify.s_("for_crop", "en", crop=label), 1)
        doc = self.a.reg.knowledge[docs[0]]
        summary = t(doc.summary, s.lang) if doc.summary else plain(doc.body)[:300]
        return (clarify.s_("for_crop", s.lang, crop=label) + summary + " " + self._verify_note(doc, s.lang)).strip()

    def _only_farm_crop(self, s: Session) -> str | None:
        crops = {c["crop"] for c in self.a.farm.get(s.user_id)["crops"] if c["crop"] in self.a.reg.calendar["crops"]}
        return crops.pop() if len(crops) == 1 else None

    def _crop_choices(self, s: Session) -> list[dict]:
        mine = [c["crop"] for c in self.a.farm.get(s.user_id)["crops"] if c["crop"] in self.a.reg.calendar["crops"]]
        choices = list(dict.fromkeys(mine)) or clarify.DEFAULT_CHOICES
        labels = [clarify.crop_label(self.a.reg.calendar, c, s.lang) for c in choices]
        return [{"label": lab, "say": lab} for lab in labels]

    def _route(self, s: Session, text: str) -> str:
        lang = s.lang
        card = howto.match(self.a.reg.howto, text)
        if card:
            return self._howto(s, card)

        toks = set(tokens(text))
        if (toks & PLAN_WORDS or any(w.startswith("வாரத்") for w in toks)) and not self.a.reg.match_service(text):
            return self._plan(s)
        if toks & TRACK_WORDS and not self.a.reg.match_service(text):
            return self._applications(s)

        svc = self.a.reg.match_service(text)
        if svc and not svc.form:
            return self._advise(s, svc, text)
        if svc:
            s.request_text = text
            return self._explain(s, svc.id)

        if toks & ELIGIBILITY_WORDS:
            s.pending_service = None
            self.a.start_form(s, "eligibility_profile")
            return s_("elig_intro", lang) + " " + self._ask_next(s)

        hits = self.a.search_knowledge(s, text, k=1)["results"]
        if hits:
            h = hits[0]
            self.f.set_topic(s, h["title"], [h["id"]])
            answer = h["summary"] or h["content"][:400]
            # a pointed English question ("how much", "which documents") gets the paragraph that answers it
            if s.lang == "en" and toks & DETAIL_WORDS and h["best_passage"]:
                answer = plain(h["best_passage"])[:400]
            doc = self.a.reg.knowledge[h["id"]]
            return f"{answer} {self._verify_note(doc, lang)}".strip()
        return s_("not_found", lang)

    # ---------------------------------------------------------------
    def _explain(self, s: Session, service_id: str) -> str:
        info = self.a.explain_service(s, service_id)
        parts = [info["deadline_note"]] if info.get("deadline_note") else []
        parts.append(info["title"] + ".")
        if not info.get("deadline_note"):
            # urgent services skip the background so the spoken reply stays short
            parts += info["summary"]
        if info["documents"]:
            sentence = s_("documents", s.lang, docs=", ".join(info["documents"]))
            parts.append(sentence)
            # the screen shows the list as a checklist card instead of a long sentence
            s.emit("documents", {"sentence": sentence, "items": info["documents"]})
        self.f.set_topic(s, info["title"], self.a.reg.services[service_id].knowledge, service_id)
        if info["form_id"]:
            n = len([f for f in self.a.reg.forms[info["form_id"]]["fields"] if not f.get("ask_if")])
            parts.append(s_("offer_form", s.lang, n=n))
            s.pending_service = service_id
        return " ".join(p for p in parts if p)

    def _advise(self, s: Session, svc, text: str) -> str:
        """Knowledge-only service: answer with the article that best fits the question."""
        ranked = {d.id: score for d, score in self.a.reg.search(text, k=len(self.a.reg.knowledge))}
        docs = sorted((self.a.reg.knowledge[k] for k in svc.knowledge), key=lambda d: -ranked.get(d.id, 0))
        best, others = docs[0], docs[1:]
        self.f.set_topic(s, t(svc.title, s.lang), [d.id for d in docs], svc.id)
        s.emit("sources", [{"id": best.id, "title": best.title, "source": best.source, "verified": best.verified}])
        answer = t(best.summary, s.lang) if best.summary else best.body[:400]
        return f"{answer} {self._verify_note(best, s.lang)}".strip()

    def _verify_note(self, doc, lang: str) -> str:
        """Scheme rules change, so those answers say "confirm at the office"; farming advice doesn't need it."""
        return s_("verify", lang) if not doc.verified and doc.approach == "info" else ""

    def _begin_form(self, s: Session, form_id: str) -> str:
        self.a.start_form(s, form_id)
        out = s_("starting", s.lang, title=t(s.form.form["title"], s.lang))
        noted = self._prefill(s, s.request_text)
        if noted:
            out += " " + s_("noted", s.lang, items=", ".join(noted))
        return out + " " + self._ask_next(s)

    # words that mean the speaker gave a date ("yesterday", "today", or a dd-mm-yyyy date)
    _DATE_HINTS = ("today", "yesterday", "aaj", "kal", "parson", "आज", "कल", "परसों", "இன்று", "இன்னைக்கு", "நேற்று", "நேத்து", "முந்தாநாள்")

    def _prefill(self, s: Session, text: str) -> list[str]:
        """Keep details already said in the first sentence, so the farmer isn't asked twice.

        Only unambiguous kinds are taken: a choice whose option word was said, a date when a
        date word was said, and a number spoken right next to its unit ("2 acres", "5 HP").
        Everything is read back before submission anyway."""
        if not text or s.form.form.get("kind") == "profile":
            return []
        low = normalize(text).lower()
        toks = tokens(text)
        noted = []
        for f in s.form.fields:
            if f["id"] in s.form.values:
                continue
            value = None
            try:
                if f.get("type") == "choice":
                    value = coerce(f, text, s.lang)
                elif f.get("type") == "date" and (any(w in low for w in self._DATE_HINTS) or any(c.isdigit() for c in low)):
                    value = coerce(f, text, s.lang)
                elif f.get("type") == "number":
                    units = {a.lower() for a in f.get("aliases", [])}
                    for i, tok in enumerate(toks):
                        if tok in units or any(not u.isascii() and tok.startswith(u.rstrip("\u0bcd")) for u in units):
                            for near in (toks[i - 1] if i else "", toks[i + 1] if i + 1 < len(toks) else ""):
                                n = first_number(near) if near else None
                                if n is not None:
                                    value = coerce(f, n, s.lang)
                                    break
                        if value is not None:
                            break
            except FieldError:
                value = None
            if value is not None:
                s.form.values[f["id"]] = value
                noted.append(f"{t(f.get('label', f['id']), s.lang)}: {display_value(f, value, s.lang)}")
        if noted:
            s.emit("form", s.form.to_state(s.lang))
        return noted

    def _ask_next(self, s: Session) -> str:
        nxt = s.form.next_field()
        if nxt:
            return s.form.question(nxt, s.lang)
        self.a.request_confirmation(s)
        items = SEP[s.lang if s.lang in SEP else "en"].join(f"{k}: {v}" for k, v in s.form.readback(s.lang))
        return s_("readback", s.lang, items=items)

    def _continue_form(self, s: Session, text: str) -> str:
        lang = s.lang
        if is_cancel(text):
            self.a.cancel_form(s)
            return s_("cancelled", lang)

        if s.form.awaiting_confirmation:
            if is_yes(text):
                is_profile = s.form.form.get("kind") == "profile"
                res = self.a.submit_form(s, user_confirmed=True)
                if is_profile:
                    return self._eligibility_summary(res["results"], lang)
                return s_("submitted", lang, id=res["id"], to=res["submit_to"], date=res["follow_up_on"])
            f = s.form.find_field_mentioned(text, lang)
            if f:
                return self.a.edit_field(s, f["id"])["ask"]
            return s_("which_wrong", lang)

        if s.form.confirming:
            fid = s.form.confirming
            if is_yes(text):
                s.form.confirming = None
                return self._ask_next(s)
            s.form.confirming = None
            if any(c.isdigit() for c in normalize(text)):
                # they simply repeated the number: take the corrected value
                return self._save_answer(s, s.form.field(fid), text)
            return self.a.edit_field(s, fid)["ask"]

        return self._save_answer(s, s.form.next_field(), text)

    def _save_answer(self, s: Session, field: dict, text: str) -> str:
        res = self.a.set_form_fields(s, {field["id"]: text})
        if res["errors"]:
            return f"{next(iter(res['errors'].values()))} {s.form.question(field, s.lang)}"
        if field.get("confirm_digits"):
            s.form.confirming = field["id"]
            return s_("confirm_digits", s.lang, digits=spoken_digits(s.form.values[field["id"]]))
        return self._ask_next(s)

    def _eligibility_summary(self, results: list[dict], lang: str) -> str:
        yes = [r["name"] for r in results if r["status"] == "eligible"]
        maybe = [r["name"] for r in results if r["status"] == "maybe"]
        out = []
        out.append(s_("elig_result", lang, yes=", ".join(yes)) if yes else s_("elig_none", lang))
        if maybe:
            out.append(s_("elig_maybe", lang, maybe=", ".join(maybe)))
        if yes:
            out.append(s_("elig_next", lang))
        return " ".join(out)

    def _plan(self, s: Session) -> str:
        plan = self.a.get_plan(s)
        if not plan["has_crops"] and not plan["items"]:
            return s_("plan_none", s.lang)
        if not plan["items"]:
            return s_("plan_empty", s.lang)
        first = plan["items"][0]
        out = [s_("plan_head", s.lang, n=len(plan["items"]), crop=f"{first['crop']}: " if first["crop"] else "", text=first["text"])]
        if first["kind"] == "decision" and first["options"]:
            out.append(s_("plan_call", s.lang, options=OR[s.lang].join(o["label"] for o in first["options"])))
        out.append(s_("plan_tail", s.lang))
        return " ".join(out)

    def _applications(self, s: Session) -> str:
        apps = self.a.list_applications(s)["applications"]
        if not apps:
            return s_("no_apps", s.lang)
        listing = SEP["en"].join(f"{a['title']} ({a['id']}, {a['status']})" for a in apps[:5])
        return s_("apps", s.lang, list=listing)
