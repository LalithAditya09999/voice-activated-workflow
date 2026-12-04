# Velan — voice-first helper for farmers & citizens

Speak in Tamil, Hindi or English. Velan explains the scheme, tells you which documents to bring,
fills the application with you one question at a time, reads it back, and gives you a printable
form, a reference number and a follow-up date.

**Try it live: https://velan-gyfs.onrender.com** (free hosting: the first visit may take up to a minute to wake up;
use Chrome on Android or desktop for voice input).

Built for the Scaler × Wispr Flow voice-first hackathon. The **core is domain-agnostic**: everything
specific to a problem lives in `domains/` as data, so the Round 2 problem statement becomes a new
domain pack, not a rewrite.

## Run it

With Docker (no keys and no `.env` file needed):

```bash
docker compose up --build
```

Open **http://localhost:3000** in Chrome. Tap the mic, speak, tap again to stop. Without keys
Velan runs in basic offline mode and says so on screen; the main services work fully.

Optional keys: copy `.env.example` to `.env` and fill in only what you have, then run
`docker compose up --build` again.

Without Docker (Python 3.10+):

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 3000
```

Voice input needs Chrome (best on Android for Tamil/Hindi) and a page served from `localhost`
or HTTPS, because browsers only allow the microphone there.

**Try this first (the core flow):** choose தமிழ் and say *"நேற்று மழையில் என் நெல் சேதமானது,
ரெண்டு ஏக்கர்"* ("rain damaged my paddy yesterday, two acres"). Velan says the 72-hour
insurance deadline first, keeps the date, cause and acreage you already gave, asks the rest one
question at a time, reads numbers back digit by digit, reads the whole claim back, and only then
prepares it with a reference number and a printable form.

```bash
python -m pytest -q
```

### Follow-up questions

Velan keeps the topic of the conversation (`app/core/followup.py`). After "tell me about the drip subsidy",
short follow-ups such as "how much?", "what documents?", "where do I apply?", "tell me more",
"what about pests?", "எவ்வளவு கிடைக்கும்?" or "कितना मिलेगा?" are answered from that topic: the amount, the
form's document list, where to apply, or the matching paragraph of the article. Naming a new scheme
changes the topic. The screen shows "Talking about: …" with ✕ to clear it, and suggested next questions.
"No" to "shall I fill the form?" keeps the topic; "yes" later still starts the application.
Whole conversations are tested in `tests/test_conversation.py`.

### Answers in the farmer's language, and "which crop?"

- **Short answers in Tamil, Hindi and English** (`domains/*/facts.json`): amount, who is eligible, when and where
  for the main schemes (PM-KISAN, crop insurance, drip, solar pump, Kisan Credit Card, soil test, farm power,
  machinery, Farmer ID, pensions). Follow-ups such as "வட்டி எவ்வளவு?" or "कौन पात्र है?" are answered in the
  farmer's language, not from the English article text.
- **"Which crop?" instead of guessing** (`app/core/clarify.py`): "what fertiliser should I give?" depends on the
  crop. Velan uses the crop of the current topic, or the farmer's only crop in My farm; otherwise it asks, with
  crop buttons, and answers from that crop's own guide. General questions ("chemical or organic?") are not asked.
- **Weather**: Velan works offline, so it can't see the forecast; weather questions point to the IMD Meghdoot
  and Damini apps and the Kisan Call Centre, and crop damage from rain still goes to crop insurance.

### Practical answers: what to do, step by step

For the most common problems Velan answers with **one plain sentence and 2–4 numbered steps**, spoken aloud and
shown as a checklist, in Tamil, Hindi and English (`domains/*/howto.json`, matched in `app/core/howto.py`):
PM-KISAN money not arriving, pension stopped, red palm weevil, rhinoceros beetle, jeevamirtham recipe, yellow
banana leaves, paddy fertiliser, and selling vegetables for a fair price. Each step comes from the linked
article; where a dose depends on the farm, the answer says who to ask instead of guessing. "Which is better,
chemical or organic?" never gets steps: it still gets both sides, and the farmer chooses. Farming advice no
longer ends with "confirm the rules at the office"; scheme answers still do.

To add one: copy a card in `howto.json`, set `doc` to the article it comes from, list the trigger words in
`when` (one group per idea, e.g. the crop and the problem), and write the steps in all three languages.

### Conversation mode with Sarvam AI

With `SARVAM_API_KEY` set (and no Claude key), Velan talks through Sarvam's `sarvam-105b-conversations` model
(`app/core/sarvam_agent.py`): natural, everyday Tamil, Hindi and English, with follow-ups that keep the thread.
It is **grounded**: before every turn Velan searches its own checked articles, practical steps and short
Tamil/Hindi answers and gives them to the model with the question, and the model uses Velan's tools (search,
forms, My farm) exactly like the Claude mode. The same key switches on Sarvam speech-to-text (Saaras v4, with
scheme and place names as keyterms). Sarvam's Tamil voices (Bulbul v3) cost about ₹1 a reply, so they stay
off unless `VELAN_SARVAM_VOICE=on`; otherwise the phone's own voice speaks.

**When an answer takes too long:** if Sarvam hasn't answered within `VELAN_ANSWER_SECONDS` (default 8), that
turn is answered instantly by the offline assistant (same checked facts, less chatty); the conversation
history is kept. **When listening or speaking is slow:** each speech service gets `VELAN_SPEECH_SECONDS`
(default 6), then the next takes over: Wispr Flow → Sarvam → **Bhashini** for listening, Sarvam voice (if on)
→ **Bhashini** for speaking, and finally the phone's own voice (`app/core/bhashini.py`). Bhashini, the
Government of India's free language platform, has no chat model, so it covers speech only. It needs an
approved account at dashboard.bhashini.co.in (`BHASHINI_USER_ID`, `BHASHINI_API_KEY`, `BHASHINI_PIPELINE_ID`).

**Daily limits** (`app/core/limits.py`): each visitor gets 30 AI answers and 60 Sarvam speech-to-text clips a
day, counted by browser id and internet address together, and the whole app is capped at 2,000 AI answers a day
(about ₹14 at Sarvam's current price). Over a limit, Velan says so once and keeps helping with the free offline
assistant and the phone's own speech recognition. Counts are kept in `data/usage.db`, so a restart doesn't reset
them. Change them with `VELAN_AI_TURNS_PER_VISITOR`, `VELAN_AI_TURNS_TOTAL`, `VELAN_STT_PER_VISITOR` and
`VELAN_STT_TOTAL`. `scripts/sarvam_first_call.py` is a one-call check.

### Voice: Wispr Flow first

Velan listens through **Wispr Flow** when `WISPR_API_KEY` is set (`app/core/speech.py`). The phone records,
converts to 16 kHz mono WAV, and the server sends it to Wispr Flow's REST API with the language forced to
the one the farmer picked and a dictionary of words general speech models miss (PM-KISAN, patta, adangal,
e-Sevai, Theni, Cumbum, jeevamirtham…). If Wispr Flow is unavailable it falls back to Sarvam AI, then to the
phone's own recognition, so the app always works. Wispr Flow's API is exclusive access: apply at
https://platform.wisprflow.ai. Tested against a fake server that checks the documented request format
(`tests/test_wispr.py`) and end to end in Chromium with a fake microphone.

**Status:** built to Wispr Flow's official API docs and tested against a mock server. It switches on
with an API key (requested from Wispr Flow). Until then the live demo uses the phone's own speech recognition.

### Live demo (free hosting on Render)

1. Sign in at render.com with GitHub.
2. **New → Blueprint**, pick this repository. Render reads `render.yaml` and builds the Dockerfile.
3. Wait for the build (a few minutes), then open the `https://velan-….onrender.com` link.

It runs in offline mode with no keys. Each browser gets its own private farm and applications.
The free plan sleeps when idle (the first visit takes about a minute to wake) and doesn't keep data across
restarts, which is fine for a demo. Voice input needs HTTPS, which Render provides.

### Modes

| Setting | What you get |
|---|---|
| No keys | **Offline agent** — keyword routing + step-by-step forms. Works with no internet for the AI part; good as a demo safety net. |
| `ANTHROPIC_API_KEY` | **Claude agent** (`claude-opus-5-5`, low effort for snappy voice turns) — understands free, code-mixed speech ("en peru Murugan, Erode district, 5 HP solar venum"), fills several fields from one sentence, transliterates names into English for the form. Falls back to offline for a turn if the API is unreachable. |
| `SARVAM_API_KEY` | Server-side Indic speech-to-text and natural Indian voices (Sarvam). Without it the browser's own speech recognition and voices are used. |

## How it's built

```
app/
  main.py               FastAPI: /api/session, /api/chat, /api/stt, /api/tts, /api/applications/{id}/print
  core/
    domains.py          loads domain packs; knowledge search that works across Tamil/Hindi/English
    forms.py            schema-driven form engine: validation, Aadhaar masking, read-back, printable HTML
    eligibility.py      declarative "which schemes can I claim" rules with reasons
    actions.py          the actions both agents use (start form, set fields, confirm, submit, track…)
    claude_agent.py     Claude tool-use loop over those actions
    offline_agent.py    rule-based agent over the same actions
    tracker.py          SQLite: applications, status, follow-up dates
    speech.py           optional Sarvam STT/TTS
    text.py             Indic digits, yes/no/cancel in 3 languages, spoken numbers
domains/
  _common/              shared fields (name, phone, Aadhaar, village, survey no…) + eligibility profile
  farmer/               13 services: drip, PM-KISAN, crop insurance, solar pump, farm power, KCC,
                        soil health, native seeds, season planner, organic inputs, pest help,
                        native breeds, storage & pledge loans
  citizen/              income certificate, pensions, grievance, RTI
web/                    PWA: big mic button, language switch, live form bar, read-back, cards
```

Safety rules enforced by the engine, not just the prompt:
- a form **cannot be submitted** until it has been read back and the user said yes;
- Aadhaar is stored as `XXXX-XXXX-1234` only;
- every answer is validated (10-digit mobile, past dates for crop loss, number ranges, choices);
- knowledge marked `"verified": false` is shown with "verify at office".

## Two paths, side by side: conventional and organic

Velan doesn't preach one way of farming. For nutrition, seeds, pests, poultry and livestock it
gives the **common (conventional) practice** and the **organic / natural practice** (Nammalvar's
methods) next to each other, each with its strengths **and its side effects**, and lets the
farmer choose. If a farmer says "I only want organic" (or "just tell me the chemical dose"),
the Claude agent remembers that preference and leads with it.

| Article | What it compares |
|---|---|
| `compare_soil_nutrition` | Chemical fertiliser vs compost / green manure / jeevamirtham; soil, water, pest, cost and yield effects; the middle path |
| `compare_seeds` | Native vs improved (TNAU) vs hybrid vs GM: seed saving, input needs, Bt cotton facts, illegal HTBt seed |
| `compare_pest_control` | Chemical pesticides vs traps / neem / herbal repellents / bio-agents |
| `poultry_country_chicken` | Country chicken vs commercial broiler/layer |
| `integrated_farming` | Crops + cattle + goats + poultry + fish + trees; native vs crossbred cattle |
| `nammalvar_teachings`, `nammalvar_preparations` | His principles; amirtha karaisal, fish amino acid, thema mor, herbal pest repellent |

## My farm and This week: an assistant, not a manager

The farmer knows their field better than any calendar, so Velan only suggests and the farmer decides.
The rules are enforced in code (`app/core/farm.py`), not just in the prompt:

- **The farmer's word wins.** Everything in *My farm* (village, land, water source, crops and their
  dates, advice style) is edited by the farmer and marked "you set". Velan never overwrites it.
- **Nothing is learned silently.** Details Velan hears (for example, the village on a submitted form)
  become suggestions such as "I noticed these. Save them to My farm?" They are saved only if the
  farmer says yes. Aadhaar is never suggested.
- **Every plan item is a suggestion with a reason.** *This week* is built from
  `domains/farmer/calendar.json` (paddy, banana, coconut, grapes, vegetables), counted from the farmer's
  own transplanting, planting or pruning date, plus application follow-ups and the farmer's own
  reminders. Each item has a "Why?", and the farmer can mark it **Done**, **Later** (to a date they
  pick) or **Not for me**. Every mark can be undone.
- **Decisions are "Your call".** For top dressing, spraying, insurance and sell or store, Velan
  lists the options (the farmer's preferred style first, nothing removed) and records what the farmer
  picks. It never picks for them, and the Claude agent may record a choice only after the farmer says it.
- Ask by voice: "what should I do this week" / "இந்த வாரம் என்ன செய்ய வேண்டும்" / "इस हफ़्ते क्या करना है".

API: `GET/PUT /api/farm`, `POST/PUT/DELETE /api/farm/crops`, `POST /api/farm/suggestions/{id}`,
`GET /api/plan`, `POST /api/plan/items/{key}`, `POST/DELETE /api/plan/own`.
The calendar timings are general guidance and are marked for checking against TNAU and local
extension advice.

## Adding Nammalvar's books, talks and videos (with permission)

His books, recorded talks and documentaries are copyrighted by their publishers and creators, so
the app loads them only after the rights holders agree:

1. Get written permission (Vanagam / Nammalvar Ecological Foundation, the publishers, the video
   owners). Note who granted it, the date and the scope.
2. Put the text in `sources/raw/`: book text as `.txt`, PDFs (`pip install pypdf`; scanned
   books need OCR first), video subtitles/transcripts as `.srt` / `.vtt` / `.txt`.
3. Copy `sources/manifest.example.json` to `sources/manifest.json` and fill in one entry per
   source, **including the `permission` block**. Entries without it are refused.
4. `python scripts/ingest.py sources/manifest.json --dry-run`, then run it without `--dry-run`
   (add `--summarize` to generate Tamil/Hindi/English spoken summaries with Claude).
5. Review the generated `src_*.md` articles with someone who knows his teachings, then set
   `"verified": true`.

Every generated article carries the attribution line ("Used with permission of …") and the
assistant credits him when it uses his methods. `sources/raw/` and `sources/manifest.json` are
git-ignored so licensed material isn't pushed to a public repo by accident.

## Adapting to the Round 2 problem statement

1. `mkdir domains/<new>` with `domain.json`, `forms/*.json`, `knowledge/*.md`, optional `schemes.json`
   (copy the `farmer` pack's shape).
2. `VELAN_DOMAINS=<new>,citizen` in `.env`.
3. Add a test like `test_full_drip_application_in_tamil` for the main flow.

No Python changes are needed for a new set of services, forms, eligibility rules or knowledge.

## Before the demo — content checklist

The knowledge base is **sample content written from public scheme guidelines**; most articles are
marked `verified: false`. Before judging, confirm the current numbers (subsidy %, fees, limits,
portals) against the Tamil Nadu agriculture / horticulture department, TNAU Agritech and the scheme
portals, then flip `verified` to `true`. Record a few farmers and native-breed/seed dealers
describing their practices (by voice) and add them as knowledge articles; the dealer directory in
`tn_native_breeds.md` is a placeholder until dealers are verified.

## Known gaps / next steps

- Offline mode keeps names in the script they were spoken in; the Claude agent transliterates.
- Reminders are stored (follow-up date) but not yet sent — add SMS/WhatsApp (e.g. a daily job over
  `tracker.list`).
- WhatsApp voice-note channel and IVR phone line: the `/api/chat` contract is channel-independent,
  so these are thin adapters.
- Document photo → OCR check (name/survey number match) is not built yet.
- Sessions are in memory; use Redis or the DB if you run more than one server process.

## Keeping rules up to date

Government rules change, so Velan doesn't rely on a model's memory. Every fact lives in a knowledge
article with its sources, and a watcher keeps those in step with the official pages, with a person
approving each change.

1. **Sources:** `domains/<pack>/sources.json` lists the official pages each article depends on.
2. **Daily check:** `python scripts/watch_rules.py check`, run on a machine with normal internet
   (for example a cron job: `15 6 * * * cd /app && python scripts/watch_rules.py check`). It
   fetches each page, compares it with the last snapshot and queues any change. With an Anthropic
   key it adds an AI summary of what changed (rule, old value, new value, effective date).
3. **Review:** `python scripts/watch_rules.py review`, then `approve <id> --by "Name"` or
   `reject <id> --by "Name"`. Approving records the change under "Rule updates" in the article and
   stamps `last_checked`. Nothing reaches farmers without approval.

**Search** combines keyword matching with a machine-learning retriever (character n-gram TF-IDF,
`app/core/semantic.py`) that copes with misspellings, Tamil and Hindi written in English letters,
and word endings (including Tamil case endings such as -க்கு, -இல், -கள்). `tests/search_eval.json` holds
87 realistic questions:

| | Clear questions | Hard questions | Overall |
|---|---|---|---|
| Combined search | 63 of 65 | 20 of 22 | 83 of 87 (95%) |
| Keyword search alone | 60 of 65 | 19 of 22 | 79 of 87 (91%) |

When two services match a question equally, the combined search decides which one fits the whole
question (so "தென்னைக்கு எவ்வளவு உரம்" goes to coconut care, not the general soil test).

## Knowledge base

40 articles: subsidy, credit and insurance articles; season, seed, organic and pest guides; crop
guides for coconut, banana, Cumbum grapes, paddy (SRI), tomato and brinjal, and millets; dairy,
goats, poultry and native breeds; selling produce and farm machinery; and citizen services (income,
community, birth and death, legal heir certificates, patta transfer, ration card, pensions,
grievances and RTI). Every article is marked `verified: false` until someone checks it against its
official source.

### How search understands people

Search runs offline with no downloads (`app/core/domains.py`, `app/core/semantic.py`):

1. **Everyday words, Tanglish and Hinglish** (`domains/_common/synonyms.json`): "sotu neer", "solar motor",
   "kudumba attai", "budhape ki pension" are mapped to the words the articles use. The same list lets a
   Tanglish request start the right application. Add a line whenever a real question misses.
2. **Joined words** from speech-to-text are split into known words: சொட்டுநீர்மானியம் → சொட்டு நீர் மானியம்.
3. **Hybrid ranking:** keyword (BM25-style) plus a character n-gram TF-IDF model that handles
   inflections, misspellings and mixed scripts.
4. **Best paragraph:** each article is also indexed paragraph by paragraph, so "how much is the pension"
   is answered from the line with the amount.
5. **The farmer's crops** from My farm nudge close results up. Nothing is hidden.

Measured on `tests/search_eval.json` (top result correct):

| Question set | Before | Now |
|---|---|---|
| Clear questions (65) | 64 | 65 |
| Hard: misspelt, romanised, joined (22) | 21 | 22 |
| Spoken style: Tanglish, Hinglish, code-mixed (50) | — | 49 |
| 20 of those, scored before any tuning on them | 11 | 14 |
| **Real farmer questions from YouTube comments (50)** | **33 (first, untuned)** | **43** |

**A trained model (tried, switched off).** `scripts/train_query_model.py` trains a naive-Bayes model on the
465 other collected comments, labelled roughly by the topic they were collected under. On held-back comments it
helped (21 → 37 of 93), but every blend weight that helped also hurt the hand-labelled questions (65 → 20 at its
best validation weight), so a plain blend was rejected. It now steps in **only when the search is unsure and the model is sure**,
and the trainer accepts a setting only if **no** hand-labelled set gets worse (a test enforces this too).
With the YouTube comments it ships at weight 0.3 (held-back comments 21 → 24 of 93, every hand-labelled set
unchanged). Retrain with Kisan Call Centre questions: `python scripts/collect_farmer_questions.py kcc ...`,
then `label`, then `python scripts/train_query_model.py`; on 842 Theni and Madurai KCC questions an ungated
model lifted helpline-style questions from 60 to 130 of 169.

The YouTube set is the most honest test: 50 questions farmers actually typed under Tamil farming
videos (drip, PM-KISAN, insurance, coconut, banana, paddy, pensions, patta, ration card, jeevamirtham,
native cattle, free farm power and more), stored as text only with no names, channels or links.
The first, untuned score was 33/50; the misses showed real content gaps (sowing certificate, banana
summer care, soil pH, Tamil names for KCC and pensions), which were added. Most remaining misses
only make sense next to their video, which Velan gets from the conversation instead.
To refresh it: `scripts/` has no collector on purpose; the one-off script used the YouTube Data API
and kept only question text.
