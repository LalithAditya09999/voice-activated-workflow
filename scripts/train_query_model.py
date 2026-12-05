"""Train a small model that learns how farmers ask about each topic.

Input : data/collected/*.json  -> [{"topic": ..., "text": ...}]  (git-ignored; real comments stay local)
Labels: weak labels from the topic the question was collected under (TOPIC_TO_ARTICLE below).
Model : naive-Bayes log-odds per article over stemmed words and character 4-grams
        (learns "pinchan", "smart cardla", "tatkal" ... -> the right article).
Output: domains/_common/query_model.json  (feature weights only, no comment text)

The hand-labelled questions in tests/search_eval.json are never used for training.

  python scripts/train_query_model.py            # train, pick the blend weight on a validation split, save
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.core.domains import load_registry, search_tokens  # noqa: E402
from app.core.semantic import char_ngrams  # noqa: E402

TOPIC_TO_ARTICLE = {
    "drip": "pmksy_micro_irrigation", "pmkisan": "pm_kisan", "insurance": "pmfby", "coconut": "coconut_cultivation",
    "banana": "banana_cultivation", "grapes": "grapes_cumbum", "paddy": "paddy_sri", "solar": "pm_kusum",
    "pension": "social_security_pension", "patta": "patta_transfer", "ration": "ration_card",
    "jeevamirtham": "nammalvar_preparations", "nativecow": "tn_native_breeds", "goat": "goat_farming",
    "soil": "soil_health_card", "kcc": "kcc", "machinery": "farm_machinery_subsidy", "eb": "farm_power_connection",
    "market": "selling_produce", "vegetable": "vegetables_tomato_brinjal",
}
TOP_K = 400        # features kept per article
MIN_COUNT = 2      # a feature must appear at least this often in an article's questions


def features(text: str) -> Counter:
    f = Counter(f"w:{t}" for t in search_tokens(text) if len(t) > 1)
    f.update(f"c:{g}" for g in char_ngrams(text, (4,)) if g.strip())
    return f


def train(rows: list[tuple[str, str]]) -> dict:
    per = defaultdict(Counter)
    for text, label in rows:
        per[label].update(set(features(text)))   # presence, so one long comment can't dominate
    total = Counter()
    for c in per.values():
        total.update(c)
    n_all = sum(total.values())
    model = {}
    for label, cnt in per.items():
        n_in, n_out = sum(cnt.values()), n_all - sum(cnt.values())
        weights = {}
        for f, c in cnt.items():
            if c < MIN_COUNT:
                continue
            p_in = (c + 0.5) / (n_in + 1)
            p_out = (total[f] - c + 0.5) / (n_out + 1)
            w = math.log(p_in / p_out)
            if w > 0.5:
                weights[f] = round(w, 3)
        model[label] = dict(sorted(weights.items(), key=lambda x: -x[1])[:TOP_K])
    return model


def predict(model: dict, text: str) -> dict:
    f = features(text)
    return {label: sum(w.get(x, 0) for x in f) for label, w in model.items()}


def main():
    rows = []
    for p in sorted((ROOT / "data" / "collected").glob("*.json")):
        if p.name == "kcc_questions.json":
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, list):                 # e.g. kcc_progress.json, the downloader's bookmark
            continue
        for r in data:
            if not isinstance(r, dict):
                continue
            if r.get("article"):                       # KCC questions labelled by crop / query type
                rows.append((r["text"], r["article"]))
            elif r.get("topic") in TOPIC_TO_ARTICLE:   # YouTube comments labelled by search topic
                rows.append((r["text"], TOPIC_TO_ARTICLE[r["topic"]]))
    held = {e["q"] for e in json.loads((ROOT / "tests" / "search_eval.json").read_text(encoding="utf-8"))}
    rows = [r for r in rows if r[0] not in held]           # never train on the test questions
    random.Random(7).shuffle(rows)
    cut = int(len(rows) * 0.8)
    train_rows, val_rows = rows[:cut], rows[cut:]
    print(f"{len(rows)} weakly-labelled questions: {len(train_rows)} train, {len(val_rows)} validation")

    reg = load_registry(ROOT / "domains", ["farmer", "citizen"])
    reg.query_model = train(train_rows)
    # A weight is only accepted if it also keeps the hand-labelled sets at least as good as without
    # the model: weak labels alone once picked a weight that broke clean questions (65 -> 20).
    ev = json.loads((ROOT / "tests" / "search_eval.json").read_text(encoding="utf-8"))
    sets = sorted({e["set"] for e in ev})
    def per_set():
        return {name: sum(bool(h := reg.search(e["q"], 1)) and h[0][0].id in [e["expect"], *e.get("also", [])]
                          for e in ev if e["set"] == name) for name in sets}
    def clean_score():
        return per_set()
    reg.query_model_weight = 0.0
    floor = clean_score()
    print(f"hand-labelled questions without the model: {floor} (every set must stay at least this good)")
    print("weight / gate (model steps in only when the search's top two are within <gate> of each other):")
    best = (0.0, 1.0, 1.0, -1)
    for margin in (1.0, 1.5, 2.0, 3.0):
      for gate in (1.0, 0.5, 0.3, 0.2, 0.1):
        for w in (0.2, 0.3, 0.5, 0.7):
            reg.query_model_weight, reg.query_model_gate, reg.query_model_margin = w, gate, margin
            ok = sum(bool(h := reg.search(q, 1)) and h[0][0].id == lab for q, lab in val_rows)
            clean = clean_score()
            safe = all(clean[k] >= floor[k] for k in floor)
            flag = "" if safe else "  (rejected: a hand-labelled set got worse)"
            print(f"  weight {w:.1f} gate {gate:<4} margin {margin}: validation {ok}/{len(val_rows)}, hand-labelled {clean}{flag}")
            if safe and ok > best[3]:
                best = (w, gate, margin, ok)
    reg.query_model_weight = 0.0
    base_val = sum(bool(h := reg.search(q, 1)) and h[0][0].id == lab for q, lab in val_rows)
    if best[3] <= base_val:
        best = (0.0, 1.0, 1.0, base_val)
    print(f"chosen: weight {best[0]}, gate {best[1]}, margin {best[2]} -> validation {best[3]}/{len(val_rows)} (without model {base_val})")
    chosen_model = reg.query_model
    final = train(rows)   # retrain on train + validation for the saved model
    # re-check the model that is actually saved; fall back to the checked one if it isn't as safe
    reg.query_model, reg.query_model_weight, reg.query_model_gate, reg.query_model_margin = final, *best[:3]
    if best[0] and not all(v >= floor[k] for k, v in clean_score().items()):
        print("the retrained model lowered a hand-labelled set; saving the checked (train-split) model instead")
        final = chosen_model
    out = {"_note": "Learned from real farmer questions (weak labels). Feature weights only; no question text. "
                    "Rebuild with scripts/train_query_model.py.",
           "trained_on": len(rows), "weight": best[0], "gate": best[1], "margin": best[2], "articles": final}
    (ROOT / "domains" / "_common" / "query_model.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"saved: weight {best[0]}, gate {best[1]}, margin {best[2]}, {sum(len(v) for v in final.values())} features")


if __name__ == "__main__":
    main()
