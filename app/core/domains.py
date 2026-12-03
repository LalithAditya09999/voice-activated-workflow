"""Domain packs: everything problem-specific lives in domains/<pack>/ as data.

A pack folder contains:
  domain.json        name + list of services (keywords, linked form + knowledge)
  forms/*.json       form schemas (fields may reference shared fields via "$ref")
  knowledge/*.md     knowledge articles with a small front-matter header
  schemes.json       (optional) eligibility rules evaluated against a profile

Swapping or adding a pack is how the app adapts to a new problem statement.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .semantic import CharNgramIndex, char_ngrams
from .text import normalize, tokens

# trailing Tamil / Devanagari vowel signs and virama: உரம் / உரமா / உரமும் share the stem உரம
_INDIC_SIGNS = set(chr(c) for c in [*range(0x0BBE, 0x0BCE), *range(0x093E, 0x094E), 0x0902, 0x0903])


# common Tamil case and plural endings, longest first: தென்னைக்கு / தென்னையில் / தென்னைகள் → தென்னை
_TA_SUFFIXES = sorted([
    "களுக்கு", "களுடன்", "களில்", "களின்", "களை", "கள்", "க்கான", "க்கு", "யிலிருந்து", "யில்", "யின்",
    "யுடன்", "யால்", "இல்", "ில்", "ின்", "ுடன்", "ோடு", "ால்", "ுக்கு", "யை",
], key=len, reverse=True)


def stem(tok: str) -> str:
    if tok.isascii():
        return tok
    if "\u0B80" <= tok[0] <= "\u0BFF":
        for suf in _TA_SUFFIXES:
            if tok.endswith(suf) and len(tok) - len(suf) >= 3:
                tok = tok[: -len(suf)]
                break
    while len(tok) > 2 and tok[-1] in _INDIC_SIGNS:
        tok = tok[:-1]
    return tok


def search_tokens(text: str) -> list[str]:
    return [stem(t) for t in tokens(text)]


@dataclass
class KnowledgeDoc:
    id: str
    domain: str
    title: str
    tags: list[str]
    summary: dict[str, str]
    body: str
    source: str = ""
    verified: bool = False
    approach: str = "info"   # "info" = a scheme or rule (may change); otherwise farming practice

    last_checked: str = ""

    def text_for_search(self) -> str:
        return " ".join([self.title, " ".join(self.tags), " ".join(self.summary.values()), self.body])

    def text_for_ml(self) -> str:
        # title and tags weigh more: they are what people ask about
        return " ".join([self.title] * 3 + self.tags * 2 + list(self.summary.values()) + [self.body])


@dataclass
class Service:
    id: str
    domain: str
    title: dict[str, str]
    keywords: list[str]
    form: str | None
    knowledge: list[str]


@dataclass
class Registry:
    domains: dict[str, dict] = field(default_factory=dict)
    services: dict[str, Service] = field(default_factory=dict)
    forms: dict[str, dict] = field(default_factory=dict)
    knowledge: dict[str, KnowledgeDoc] = field(default_factory=dict)
    schemes: list[dict] = field(default_factory=list)
    calendar: dict = field(default_factory=lambda: {"crops": {}})  # suggested crop calendar (farm plan)
    _idf: dict[str, float] = field(default_factory=dict)
    _doc_tf: dict[str, Counter] = field(default_factory=dict)
    _ml: CharNgramIndex | None = None
    synonyms: list[dict] = field(default_factory=list)   # how people say it -> what the articles say
    _sections: dict[str, list[tuple[str, Counter]]] = field(default_factory=dict)
    howto: list = field(default_factory=list)          # practical answers to common problems (howto.json)
    facts: dict = field(default_factory=dict)          # article id -> intent -> {en, ta, hi} short answers (facts.json)
    query_model: dict = field(default_factory=dict)   # learned from real farmer questions (scripts/train_query_model.py)
    query_model_weight: float = 0.0
    query_model_gate: float = 1.0   # step in when (top1 - top2) / top1 is below this; 1.0 = always
    query_model_margin: float = 1.0  # ...and the model's own best is this many times its second best

    # ---------- knowledge search (BM25-lite, works across scripts) ----------
    def _index(self) -> None:
        df: Counter = Counter()
        for doc in self.knowledge.values():
            tf = Counter(search_tokens(doc.text_for_search()))
            # tags and title count extra
            for t in search_tokens(doc.title + " " + " ".join(doc.tags)):
                tf[t] += 3
            self._doc_tf[doc.id] = tf
            df.update(set(tf))
        n = max(len(self.knowledge), 1)
        self._idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self._ml = CharNgramIndex().fit({d.id: d.text_for_ml() for d in self.knowledge.values()})
        # section-level index: each paragraph (with its heading) is searched on its own, so a
        # question like "how much is the pension" can land on the line that answers it
        for doc in self.knowledge.values():
            secs, heading = [], ""
            for para in re.split(r"\n\s*\n", doc.body):
                para = para.strip()
                if not para:
                    continue
                if para.startswith("#") and "\n" not in para:
                    heading = para.lstrip("# ")
                    continue
                text = (heading + "\n" + para) if heading else para
                secs.append((text, Counter(search_tokens(text))))
            self._sections[doc.id] = secs

    # ---------- understanding how people actually ask ----------
    def expand_query(self, query: str) -> str:
        """Add the article words for everyday / Tanglish / Hinglish phrasings, and split
        joined Tamil words (மண்வளஅட்டை -> மண்வள அட்டை) that speech-to-text often produces."""
        low = " " + normalize(query).lower() + " "
        extra = []
        for g in self.synonyms:
            for say in g["say"]:
                say_l = say.lower()
                hit = (f" {say_l} " in re.sub(r"[^\w\s]", " ", low)) if say_l.isascii() else (say_l in low)
                if hit:
                    extra.append(g["means"])
                    break
        for tok in tokens(query):
            if tok.isascii() or len(tok) < 6 or stem(tok) in self._idf:
                continue
            split = self._split_compound(tok)
            if split:
                extra.extend(split)
        return query if not extra else query + " " + " ".join(extra)

    def _split_compound(self, tok: str) -> list[str] | None:
        """Fewest known pieces that make up the word (dynamic programming over split points)."""
        n = len(tok)
        best: list[list[str] | None] = [None] * (n + 1)
        best[0] = []
        for end in range(2, n + 1):
            for start in range(0, end - 1):
                if best[start] is None:
                    continue
                piece = tok[start:end]
                if "\u0BBE" <= piece[0] <= "\u0BCD" or len(piece) < 2:   # never start on a vowel sign
                    continue
                if stem(piece) in self._idf:
                    cand = best[start] + [piece]
                    if best[end] is None or len(cand) < len(best[end]):
                        best[end] = cand
        return best[n] if best[n] and len(best[n]) > 1 else None

    def _learned_scores(self, text: str) -> dict[str, float]:
        f = Counter(f"w:{t}" for t in search_tokens(text) if len(t) > 1)
        f.update(f"c:{g}" for g in char_ngrams(text, (4,)) if g.strip())
        return {label: sum(w.get(x, 0) for x in f) for label, w in self.query_model.items()}

    def best_passage(self, doc_id: str, query: str) -> str:
        """The paragraph of an article that best answers the question (for reading out)."""
        q = [t for t in search_tokens(self.expand_query(query)) if len(t) > 1]
        best, best_score = "", 0.0
        for text, tf in self._sections.get(doc_id, []):
            score = sum(self._idf.get(t, 0) * min(tf.get(t, 0), 2) for t in q) / (1 + 0.002 * len(text))
            if score > best_score:
                best, best_score = text, score
        return best

    def search(self, query: str, k: int = 3, prefer: list[str] | None = None) -> list[tuple[KnowledgeDoc, float]]:
        """Hybrid retrieval: keyword (BM25-style) + character n-gram ML, each scaled to its best
        hit and averaged. Keyword wins on exact terms; the ML half catches misspellings,
        romanised Tamil/Hindi, joined words and inflections. The query is first expanded with
        everyday phrasings (domains/_common/synonyms.json). `prefer` (the farmer's own crops)
        nudges close results up; it never hides anything. See tests/search_eval.json."""
        query = self.expand_query(query)
        kw = {d.id: s for d, s in self.keyword_search(query, k=len(self.knowledge), expand=False)}
        ml = self._ml.query(query) if self._ml else {}
        top_kw, top_ml = max(kw.values(), default=0) or 1, max(ml.values(), default=0) or 1
        scores = {i: 0.5 * kw.get(i, 0) / top_kw + 0.5 * ml.get(i, 0) / top_ml for i in set(kw) | set(ml)}
        if self.query_model and self.query_model_weight:
            # the learned model only steps in when the search itself is unsure (its top two results
            # are close); confident answers are never changed by it
            ranked_now = sorted(scores.values(), reverse=True) + [0, 0]
            unsure = (ranked_now[0] - ranked_now[1]) < self.query_model_gate * (ranked_now[0] or 1)
            learned = self._learned_scores(query) if unsure else {}
            ranked_l = sorted(learned.values(), reverse=True) + [0, 0]
            top_l = ranked_l[0]
            sure = top_l > 0 and ranked_l[1] < top_l / self.query_model_margin   # and the model is clearly sure
            if sure:
                w = self.query_model_weight
                scores = {i: (1 - w) * scores.get(i, 0) + w * max(learned.get(i, 0), 0) / top_l
                          for i in set(scores) | {j for j, v in learned.items() if v > 0 and j in self.knowledge}}
        for p in prefer or []:
            p = p.lower().rstrip("s")
            for i in scores:
                doc = self.knowledge[i]
                if p and (p in doc.id or any(p in tag.lower() for tag in doc.tags)):
                    scores[i] *= 1.15
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [(self.knowledge[i], sc) for i, sc in ranked[:k] if sc > 0.05]

    def keyword_search(self, query: str, k: int = 3, expand: bool = True) -> list[tuple[KnowledgeDoc, float]]:
        if expand:
            query = self.expand_query(query)
        q = [t for t in search_tokens(query) if len(t) > 1]
        scored = []
        for doc_id, tf in self._doc_tf.items():
            length = sum(tf.values()) or 1
            score = 0.0
            for t in q:
                # prefix match lets "subsidies" hit "subsidy" and Tamil suffixed forms hit stems
                hits = tf.get(t, 0)
                if not hits and len(t) >= 4:
                    prefix = t[:5]
                    hits = 0.5 * sum(c for w, c in tf.items() if w.startswith(prefix))
                if hits:
                    idf = self._idf.get(t, max(self._idf.values(), default=1.0) / 2)
                    score += idf * (hits * 2.2) / (hits + 1.2 * (0.25 + 0.75 * length / 400))
            if score > 0:
                scored.append((self.knowledge[doc_id], score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:k]

    def match_service(self, text: str) -> Service | None:
        found = self._match_service(text)
        if found:
            return found
        # nothing matched the words as said: try everyday / Tanglish phrasings ("sotu neer venum")
        expanded = self.expand_query(text)
        return self._match_service(expanded) if expanded != text else None

    def _match_service(self, text: str) -> Service | None:
        low = normalize(text).lower()
        toks = set(tokens(text))
        scores: dict[str, int] = {}
        for svc in self.services.values():
            score = 0
            for kw in svc.keywords:
                kw_l = kw.lower()
                # Tamil nouns ending in a virama (சேதம்) inflect by replacing it (சேதமானது, சேதமாக):
                # dropping the final virama lets the stem match the inflected forms.
                if kw_l.endswith("்") and len(kw_l) > 3:
                    kw_l = kw_l[:-1]
                if " " in kw_l or not kw_l.isascii():
                    score += 2 * (kw_l in low)
                else:
                    score += 2 * (kw_l in toks) + (any(t.startswith(kw_l) for t in toks) and kw_l not in toks)
            scores[svc.id] = score
        best_score = max(scores.values(), default=0)
        if best_score < 2:
            return None
        tied = [sid for sid, sc in scores.items() if sc == best_score]
        if len(tied) == 1:
            return self.services[tied[0]]
        # several services match equally: let the hybrid search decide which one's articles fit the whole question
        rank = {d.id: sc for d, sc in self.search(text, k=len(self.knowledge))}
        return max((self.services[sid] for sid in tied), key=lambda svc: max((rank.get(k, 0) for k in svc.knowledge), default=0))


_FRONT_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.S)


def _parse_md(path: Path, domain: str) -> KnowledgeDoc:
    raw = path.read_text(encoding="utf-8")
    m = _FRONT_RE.match(raw)
    meta: dict = {}
    body = raw
    if m:
        meta = json.loads(m.group(1))
        body = m.group(2).strip()
    return KnowledgeDoc(
        id=meta.get("id", path.stem),
        domain=domain,
        title=meta.get("title", path.stem),
        tags=meta.get("tags", []),
        summary=meta.get("summary", {}),
        body=body,
        source=meta.get("source", ""),
        verified=bool(meta.get("verified", False)),
        approach=meta.get("approach", "info"),
        last_checked=meta.get("last_checked", ""),
    )


def _resolve_fields(form: dict, common: dict) -> dict:
    resolved = []
    for f in form.get("fields", []):
        if "$ref" in f:
            base = dict(common[f["$ref"]])
            base.update({k: v for k, v in f.items() if k != "$ref"})
            base.setdefault("id", f["$ref"])
            f = base
        resolved.append(f)
    form["fields"] = resolved
    return form


def load_registry(domains_dir: Path, enabled: list[str]) -> Registry:
    reg = Registry()
    common_path = domains_dir / "_common" / "fields.json"
    common = json.loads(common_path.read_text(encoding="utf-8")) if common_path.exists() else {}
    # shared forms (e.g. the eligibility profile) are available whichever packs are enabled
    for fp in sorted((domains_dir / "_common" / "forms").glob("*.json")):
        form = json.loads(fp.read_text(encoding="utf-8"))
        form["domain"] = "_common"
        reg.forms[form["id"]] = _resolve_fields(form, common)

    for name in enabled:
        pack = domains_dir / name
        if not pack.is_dir():
            raise FileNotFoundError(f"Domain pack not found: {pack}")
        meta = json.loads((pack / "domain.json").read_text(encoding="utf-8"))
        reg.domains[name] = meta
        for svc in meta.get("services", []):
            reg.services[svc["id"]] = Service(
                id=svc["id"], domain=name, title=svc["title"], keywords=svc.get("keywords", []),
                form=svc.get("form"), knowledge=svc.get("knowledge", []),
            )
        for fp in sorted((pack / "forms").glob("*.json")):
            form = json.loads(fp.read_text(encoding="utf-8"))
            form["domain"] = name
            reg.forms[form["id"]] = _resolve_fields(form, common)
        for kp in sorted((pack / "knowledge").glob("*.md")):
            doc = _parse_md(kp, name)
            reg.knowledge[doc.id] = doc
        schemes = pack / "schemes.json"
        if schemes.exists():
            for s in json.loads(schemes.read_text(encoding="utf-8")):
                s["domain"] = name
                reg.schemes.append(s)
        howto = pack / "howto.json"
        if howto.exists():
            reg.howto.extend(json.loads(howto.read_text(encoding="utf-8")).get("cards", []))
        facts = pack / "facts.json"
        if facts.exists():
            reg.facts.update({k: v for k, v in json.loads(facts.read_text(encoding="utf-8")).items() if not k.startswith("_")})
        cal = pack / "calendar.json"
        if cal.exists():
            reg.calendar["crops"].update(json.loads(cal.read_text(encoding="utf-8")).get("crops", {}))

    # validate cross references early so a bad pack fails at startup, not mid-call
    for svc in reg.services.values():
        if svc.form and svc.form not in reg.forms:
            raise ValueError(f"Service {svc.id} references missing form {svc.form}")
        for k in svc.knowledge:
            if k not in reg.knowledge:
                raise ValueError(f"Service {svc.id} references missing knowledge doc {k}")
    qm = domains_dir / "_common" / "query_model.json"
    if qm.exists():
        data = json.loads(qm.read_text(encoding="utf-8"))
        reg.query_model = {k: v for k, v in data.get("articles", {}).items() if k in reg.knowledge}
        reg.query_model_weight = float(data.get("weight", 0))
        reg.query_model_gate = float(data.get("gate", 1.0))
        reg.query_model_margin = float(data.get("margin", 1.0))
    syn = domains_dir / "_common" / "synonyms.json"
    if syn.exists():
        reg.synonyms = json.loads(syn.read_text(encoding="utf-8")).get("groups", [])
    for card in reg.howto:
        if card["doc"] not in reg.knowledge:
            raise ValueError(f"howto card {card['id']} refers to missing article {card['doc']}")
    for doc_id in reg.facts:
        if doc_id not in reg.knowledge:
            raise ValueError(f"facts.json refers to missing article {doc_id}")
    reg._index()
    return reg
