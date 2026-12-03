"""Practical answers to common problems ("my PM-KISAN money has not come", "red palm weevil",
"how do I make jeevamirtham?"): one plain sentence, a few numbered steps, in the farmer's language.

The cards live in domains/<pack>/howto.json. A card matches when every group in its "when" list has
at least one of its words in the question. Every step is taken from the linked article.
"""
from __future__ import annotations

import re

from .forms import t
from .text import normalize


def _has(low: str, word: str) -> bool:
    w = word.lower()
    if w.isascii():
        # whole word, plural allowed: tomato / tomatoes, weevil / weevils
        return re.search(rf"(?<![a-z]){re.escape(w)}(?:e?s)?(?![a-z])", low) is not None
    return w in low


# "which is better, chemical or organic?" is the farmer's choice: it gets the side-by-side comparison, never steps
COMPARE = re.compile(r"(organic|natural|இயற்கை|जैविक).*(chemical|ரசாயன|रासायनिक)|(chemical|ரசாயன|रासायनिक).*(organic|natural|இயற்கை|जैविक)|"
                     r"which is better|எது நல்லது|எது சிறந்தது|कौन बेहतर|कौन सा अच्छा|\bvs\b|versus", re.I)


def match(cards: list[dict], text: str) -> dict | None:
    if COMPARE.search(text):
        return None
    low = " " + normalize(text).lower() + " "
    best, best_words = None, 0
    for card in cards:
        groups = card["when"]
        if all(any(_has(low, w) for w in group) for group in groups):
            # more groups = more specific ("banana" + "yellow" beats a one-word card)
            if len(groups) > best_words:
                best, best_words = card, len(groups)
    return best


def render(card: dict, lang: str) -> tuple[str, str, list[str]]:
    """(lead sentence, spoken steps, step list) in the farmer's language."""
    lead = t(card["answer"], lang)
    steps = card["steps"].get(lang) or card["steps"]["en"]
    spoken = " ".join(f"{i}. {step}" for i, step in enumerate(steps, 1))
    return lead, spoken, steps
