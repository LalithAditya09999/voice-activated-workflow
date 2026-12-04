"""Collect real farmer questions for testing and training Velan's search.

Sources (official APIs only, polite rate limits):
  kcc      Kisan Call Centre query logs on data.gov.in (Open Government Data licence). Real questions
           farmers asked the helpline, with crop and query type. Filtered to Tamil Nadu by default.
  youtube  Comments on Tamil farming videos via the YouTube Data API (question text only).

Run it on your own computer: data.gov.in often refuses connections from outside India.

  # 1. Get a free key: sign in at https://data.gov.in -> My Account -> generate API key
  python scripts/collect_farmer_questions.py kcc --api-key YOUR_KEY --districts THENI,MADURAI
  python scripts/collect_farmer_questions.py kcc --api-key YOUR_KEY --fields      # just show the columns
  python scripts/collect_farmer_questions.py kcc --api-key YOUR_KEY              # every Tamil Nadu record
  python scripts/collect_farmer_questions.py kcc --api-key YOUR_KEY --state ALL  # all of India (very large)
  # A long download that stops (network, server) carries on where it left off: run the same command again.
  # 2. optional
  python scripts/collect_farmer_questions.py youtube --api-key YOUR_YOUTUBE_KEY

Output goes to data/collected/ (git-ignored). Then label and train:
  python scripts/collect_farmer_questions.py label        # adds an "article" to each KCC question it can map
  python scripts/train_query_model.py

Nothing personal is kept: KCC logs have no farmer names; YouTube keeps comment text only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "collected"
KCC_RESOURCE = "cef25fe2-9231-4128-8aec-2c948fedd43f"
UA = {"User-Agent": "velan-research-collector/1.0"}


def get_json(url: str, tries: int = 4) -> dict:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if i == tries - 1:
                raise
            wait = 3 * (i + 1)
            print(f"  retry in {wait}s ({e})", file=sys.stderr)
            time.sleep(wait)
    return {}


def pick(rec: dict, *names: str) -> str:
    """Field names differ between KCC resources (StateName / state_name / ...)."""
    low = {k.lower().replace("_", ""): v for k, v in rec.items()}
    for n in names:
        v = low.get(n.lower().replace("_", ""))
        if v not in (None, "", "NA"):
            return str(v).strip()
    return ""


# ---------------------------------------------------------------- KCC
def kcc(args):
    base = f"https://api.data.gov.in/resource/{args.resource}"
    params = {"api-key": args.api_key, "format": "json", "limit": args.page}
    if args.state and args.state.upper() != "ALL":
        params[f"filters[{args.state_field}]"] = args.state
    first = get_json(base + "?" + urllib.parse.urlencode({**params, "limit": 3}))
    if "records" not in first:
        sys.exit(f"Unexpected answer from data.gov.in: {str(first)[:300]}")
    fields = [f.get("id") or f.get("name") for f in first.get("field", [])] or list((first["records"] or [{}])[0])
    print(f"{first.get('title', 'dataset')}: total {first.get('total')} records; columns: {fields}")
    if args.fields:
        for r in first["records"]:
            print(r)
        return
    if not first["records"]:
        sys.exit(f"No records with {args.state_field}={args.state}. Run with --fields to see the column names, "
                 f"then pass --state-field / --state to match.")

    districts = {d.strip().upper() for d in args.districts.split(",") if d.strip()}
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / "kcc_questions.jsonl"
    progress = OUT / "kcc_progress.json"       # where a long download stopped, so it can carry on
    total = int(first.get("total") or 0)
    limit = args.max if args.max > 0 else total or 10**9
    seen, kept, offset = set(), 0, 0
    mode = "w"
    if args.resume and out_path.exists() and progress.exists():
        state = json.loads(progress.read_text(encoding="utf-8"))
        if state.get("params") == {k: v for k, v in params.items() if k != "api-key"}:
            offset = state["offset"]
            for line in out_path.open(encoding="utf-8"):
                seen.add(json.loads(line)["text"].lower())
            kept, mode = len(seen), "a"
            print(f"resuming at record {offset} with {kept} questions already saved")
        else:
            print("previous download used different settings; starting over")
    with out_path.open(mode, encoding="utf-8") as out:
        while offset < limit:
            try:
                page = get_json(base + "?" + urllib.parse.urlencode({**params, "offset": offset}), tries=8)
            except Exception as e:
                out.flush()
                sys.exit(f"stopped at record {offset} ({e}). Run the same command again to carry on.")
            recs = page.get("records", [])
            if not recs:
                break
            for r in recs:
                text = pick(r, "QueryText", "query_text", "query")
                if not text or len(text) < 6:
                    continue
                district = pick(r, "DistrictName", "district_name", "district").upper()
                if districts and district not in districts:
                    continue
                key = text.lower()
                if key in seen:
                    continue
                seen.add(key)
                out.write(json.dumps({
                    "source": "kcc", "text": text, "district": district,
                    "crop": pick(r, "Crop", "crop"), "query_type": pick(r, "QueryType", "query_type"),
                    "category": pick(r, "Category", "category"), "sector": pick(r, "Sector", "sector"),
                    "season": pick(r, "Season", "season"), "answer": pick(r, "KccAns", "kcc_ans", "answer"),
                }, ensure_ascii=False) + "\n")
                kept += 1
            offset += len(recs)
            out.flush()
            progress.write_text(json.dumps({"offset": offset, "params": {k: v for k, v in params.items()
                                                                          if k != "api-key"}}), encoding="utf-8")
            print(f"  read {offset}" + (f" of {total}" if total else "") + f", kept {kept}")
            time.sleep(args.delay)   # be polite to the government server
    print(f"saved {kept} questions -> {out_path.relative_to(ROOT)}")


# ---------------------------------------------------------------- labelling KCC with its own crop / query type
CROP_ARTICLE = {
    "paddy": "paddy_sri", "rice": "paddy_sri", "coconut": "coconut_cultivation", "banana": "banana_cultivation",
    "grape": "grapes_cumbum", "tomato": "vegetables_tomato_brinjal", "brinjal": "vegetables_tomato_brinjal",
    "bhindi": "vegetables_tomato_brinjal", "chilli": "vegetables_tomato_brinjal", "millet": "millets_rainfed",
    "ragi": "millets_rainfed", "cumbu": "millets_rainfed", "bajra": "millets_rainfed", "cholam": "millets_rainfed",
    "goat": "goat_farming", "poultry": "poultry_country_chicken", "chicken": "poultry_country_chicken",
    "cow": "dairy_cattle_care", "cattle": "dairy_cattle_care", "buffalo": "dairy_cattle_care",
}
TEXT_ARTICLE = [  # checked in order: schemes first, they are the clearest
    (r"pm[\s-]*kisan|samman nidhi", "pm_kisan"),
    (r"fasal bima|crop insurance|pmfby|insurance", "pmfby"),
    (r"kisan credit|\bkcc\b|crop loan", "kcc"),
    (r"drip|sprinkler|micro irrigation", "pmksy_micro_irrigation"),
    (r"solar pump|kusum", "pm_kusum"),
    (r"soil health card|soil test", "soil_health_card"),
    (r"tractor|power tiller|machinery|custom hiring", "farm_machinery_subsidy"),
    (r"market price|mandi|selling|e-?nam", "selling_produce"),
    (r"farmer id|agristack|farmer registry", "farmer_id_agristack"),
    (r"jeevamrut|jeevamirt|panchagavya|panchakavya", "nammalvar_preparations"),
]


def label_one(q: dict) -> str | None:
    text = q["text"].lower()
    for pat, art in TEXT_ARTICLE:
        if re.search(pat, text):
            return art
    qt = (q.get("query_type") or "").lower()
    crop = (q.get("crop") or "").lower()
    if any(w in qt for w in ("weather", "others", "field preparation")):
        return None
    if "market" in qt:
        return "selling_produce"
    for c, art in CROP_ARTICLE.items():
        if c in crop:
            return art
    if "plant protection" in qt or "pest" in qt or "disease" in qt:
        return "crop_protection_ipm"
    if "fertilizer" in qt or "nutrient" in qt:
        return "soil_health_card"
    if "market" in qt:
        return "selling_produce"
    if "seed" in qt or "varieties" in qt:
        return "seed_saving"
    return None


def label(args):
    src = OUT / "kcc_questions.jsonl"
    if not src.exists():
        sys.exit("Run the kcc step first.")
    rows = [json.loads(line) for line in src.open(encoding="utf-8")]
    out, skipped = [], 0
    for q in rows:
        art = label_one(q)
        if art:
            out.append({"article": art, "text": q["text"], "source": "kcc"})
        else:
            skipped += 1
    path = OUT / "kcc_labelled.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(f"labelled {len(out)}, skipped {skipped} (weather, unclear) -> {path.relative_to(ROOT)}")
    print(Counter(o["article"] for o in out).most_common())


# ---------------------------------------------------------------- YouTube (official API, question text only)
YT_TOPICS = {
    "drip": "சொட்டு நீர் பாசனம் மானியம்", "pmkisan": "பிஎம் கிசான் பணம் வரவில்லை", "insurance": "பயிர் காப்பீடு எப்படி விண்ணப்பிப்பது",
    "coconut": "தென்னை உரம் வண்டு", "banana": "வாழை சாகுபடி உரம்", "grapes": "கம்பம் திராட்சை சாகுபடி", "paddy": "நெல் சாகுபடி உரம் பூச்சி",
    "solar": "சோலார் பம்ப் மானியம் விவசாயி", "pension": "முதியோர் உதவித்தொகை விண்ணப்பம்", "patta": "பட்டா பெயர் மாற்றம் ஆன்லைன்",
    "ration": "ரேஷன் கார்டு பெயர் சேர்ப்பது", "jeevamirtham": "ஜீவாமிர்தம் தயாரிப்பு", "nativecow": "நாட்டு மாடு இனங்கள்",
    "goat": "ஆடு வளர்ப்பு லாபம்", "soil": "மண் பரிசோதனை விவசாயம்", "kcc": "கிசான் கிரெடிட் கார்டு கடன்", "machinery": "டிராக்டர் மானியம் வேளாண் பொறியியல்",
    "eb": "விவசாய மின் இணைப்பு இலவசம்", "market": "காய்கறி விற்பனை விலை விவசாயி", "vegetable": "தக்காளி பூச்சி மருந்து",
    "farmerid": "விவசாயி அடையாள எண் பதிவு agristack",
}
QWORDS = re.compile(r"\?|எப்படி|எவ்வளவு|எங்கு|எங்கே|என்ன|எப்போ|எந்த|ஏன்|கிடைக்குமா|முடியுமா|லாமா|eppadi|evlo|enga|enna|eppo|kidaikuma|mudiyuma|epdi|kaise|kitna|kab|kahan|how|what|where|when|which", re.I)


def youtube(args):
    api = "https://www.googleapis.com/youtube/v3/"
    key = {"key": args.api_key} if args.api_key else {}
    out = []
    for topic, q in YT_TOPICS.items():
        vids = get_json(api + "search?" + urllib.parse.urlencode({**key, "part": "id", "q": q, "type": "video",
                                                                  "maxResults": args.videos, "relevanceLanguage": "ta", "regionCode": "IN"}))
        for v in vids.get("items", []):
            try:
                cs = get_json(api + "commentThreads?" + urllib.parse.urlencode({**key, "part": "snippet", "videoId": v["id"]["videoId"],
                                                                               "maxResults": 100, "textFormat": "plainText"}), tries=1)
            except Exception:
                continue   # comments disabled
            for c in cs.get("items", []):
                text = re.sub(r"\s+", " ", c["snippet"]["topLevelComment"]["snippet"]["textOriginal"]).strip()
                if 8 <= len(text) <= 220 and QWORDS.search(text) and not re.search(r"https?://|\d{10}", text):
                    out.append({"topic": topic, "text": text, "source": "youtube"})
        time.sleep(args.delay)
    seen, uniq = set(), []
    for o in out:
        if o["text"].lower() not in seen:
            seen.add(o["text"].lower())
            uniq.append(o)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "youtube_questions.json").write_text(json.dumps(uniq, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"saved {len(uniq)} questions -> data/collected/youtube_questions.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("kcc", help="Kisan Call Centre questions from data.gov.in")
    k.add_argument("--api-key", required=True, help="free key from data.gov.in -> My Account")
    k.add_argument("--resource", default=KCC_RESOURCE)
    k.add_argument("--state", default="TAMILNADU")
    k.add_argument("--state-field", default="StateName")
    k.add_argument("--districts", default="", help="e.g. THENI,MADURAI (empty = whole state)")
    k.add_argument("--max", type=int, default=0, help="records to read; 0 = everything")
    k.add_argument("--resume", action=argparse.BooleanOptionalAction, default=True,
                   help="carry on from where the last run stopped (default); --no-resume starts over")
    k.add_argument("--page", type=int, default=500)
    k.add_argument("--delay", type=float, default=1.0)
    k.add_argument("--fields", action="store_true", help="only show the dataset's columns and a sample")
    sub.add_parser("label", help="label KCC questions by their crop / query type")
    y = sub.add_parser("youtube", help="questions from Tamil farming video comments (official API)")
    y.add_argument("--api-key", default="", help="YouTube Data API key (or let a proxy add it)")
    y.add_argument("--videos", type=int, default=5)
    y.add_argument("--delay", type=float, default=0.5)
    a = ap.parse_args()
    {"kcc": kcc, "label": label, "youtube": youtube}[a.cmd](a)


if __name__ == "__main__":
    main()
