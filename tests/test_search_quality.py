"""Guards search quality on realistic questions (clear and hard: misspellings,
romanised Tamil/Hindi, joined words). Run `python -m pytest tests/test_search_quality.py -q -s`
to see the scores."""
import json
from pathlib import Path

from app.core.domains import load_registry

ROOT = Path(__file__).resolve().parent.parent
EVAL = json.loads((ROOT / "tests" / "search_eval.json").read_text(encoding="utf-8"))


def score(fn, subset):
    return sum(bool(fn(e["q"])[:1]) and fn(e["q"])[0] in [e["expect"], *e.get("also", [])] for e in subset)


def test_hybrid_beats_or_matches_keyword_search():
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    hybrid = lambda q: [d.id for d, _ in reg.search(q, 3)]
    keyword = lambda q: [d.id for d, _ in reg.keyword_search(q, 3)]
    for name in ("clear", "hard", "spoken"):
        subset = [e for e in EVAL if e["set"] == name]
        h, k = score(hybrid, subset), score(keyword, subset)
        print(f"{name}: hybrid {h}/{len(subset)}  keyword {k}/{len(subset)}")
        assert h >= k
    clear = [e for e in EVAL if e["set"] == "clear"]
    hard = [e for e in EVAL if e["set"] == "hard"]
    spoken = [e for e in EVAL if e["set"] == "spoken"]
    assert score(hybrid, clear) >= 64 and score(hybrid, hard) >= 21 and score(hybrid, spoken) >= 47


def test_real_farmer_questions_from_youtube_comments():
    """50 real questions from comments on Tamil farming videos (text only, no names or links).
    First scored before any tuning: 33/50. Kept as a regression guard."""
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    youtube = [e for e in EVAL if e["set"] == "youtube"]
    assert len(youtube) == 50
    assert score(lambda q: [d.id for d, _ in reg.search(q, 3)], youtube) >= 42


def test_everyday_words_and_joined_words_are_understood():
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    assert "solar pump" in reg.expand_query("solar motor for my borewell")
    assert reg._split_compound("சொட்டுநீர்மானியம்") == ["சொட்டு", "நீர்", "மானியம்"]
    assert reg.expand_query("drip subsidy") .count("drip irrigation") == 1   # no runaway expansion


def test_best_passage_answers_the_question():
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    p = reg.best_passage("social_security_pension", "how much is the pension amount")
    assert "1,200" in p


def test_farmers_crops_nudge_but_never_hide():
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    n = len(reg.knowledge)
    q = "how often should I water the crop"
    plain = dict((d.id, sc) for d, sc in reg.search(q, n))
    nudged = dict((d.id, sc) for d, sc in reg.search(q, n, prefer=["banana"]))
    assert set(plain) == set(nudged)                      # nothing hidden
    assert nudged["banana_cultivation"] > plain["banana_cultivation"]
    plain, nudged = sorted(plain, key=plain.get, reverse=True), sorted(nudged, key=nudged.get, reverse=True)
    assert nudged.index("banana_cultivation") <= plain.index("banana_cultivation")
    assert nudged[0] == plain[0] or nudged[0] == "banana_cultivation"


def test_tanglish_requests_start_the_right_service():
    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    cases = {"sotu neer subsidy venum": "drip_irrigation", "muthiyor ooyvoothiyam apply pannanum": "old_age_pension",
             "varumana sandrithal vaanganum": "income_certificate", "solar motor venum": "solar_pump",
             "Netru mazhaiyil en nel sedham aachu": "crop_insurance"}
    for q, want in cases.items():
        assert reg.match_service(q).id == want, q


def test_learned_model_never_makes_a_question_set_worse():
    """The shipped query model must not lower any hand-labelled set compared with search alone."""
    with_model = load_registry(ROOT / "domains", ["farmer", "citizen"])
    without = load_registry(ROOT / "domains", ["farmer", "citizen"])
    without.query_model_weight = 0.0
    for name in sorted({e["set"] for e in EVAL}):
        subset = [e for e in EVAL if e["set"] == name]
        a = score(lambda q: [d.id for d, _ in with_model.search(q, 3)], subset)
        b = score(lambda q: [d.id for d, _ in without.search(q, 3)], subset)
        assert a >= b, f"{name}: {a} with the model < {b} without"
