"""Ask "which crop?" instead of guessing.

"What fertiliser should I give?" has a different answer for paddy, coconut and banana. When a
farming question names no crop, Velan uses the farmer's own crop from My farm if there is
exactly one, the crop of the current topic if there is one, and otherwise asks which crop.
"""
from __future__ import annotations

import re

from .forms import t
from .text import normalize

# crop -> words farmers use for it (English, Tamil, Hindi, Tanglish)
CROP_WORDS = {
    "paddy": ["paddy", "rice", "nel", "nellu", "dhan", "நெல்", "நெல்லு", "धान", "चावल", "samba", "kuruvai", "சம்பா", "குறுவை"],
    "coconut": ["coconut", "thennai", "thenna", "தென்னை", "தேங்காய்", "नारियल", "nariyal"],
    "banana": ["banana", "vazhai", "vaazhai", "sevvazhai", "வாழை", "செவ்வாழை", "केला", "kela"],
    "grapes": ["grape", "grapes", "thratchai", "திராட்சை", "अंगूर", "angoor"],
    "vegetables": ["vegetable", "vegetables", "tomato", "brinjal", "thakkali", "kathiri", "chilli", "bhindi", "okra",
                   "காய்கறி", "தக்காளி", "கத்தரி", "மிளகாய்", "வெண்டை", "सब्ज़ी", "सब्जी", "टमाटर", "बैंगन", "मिर्च"],
}
# crops Velan has no guide for yet: naming one still means "don't ask which crop"
OTHER_CROPS = ["cotton", "groundnut", "maize", "sugarcane", "tapioca", "cassava", "kappa", "turmeric", "millet", "ragi",
               "ulundhu", "mango", "jasmine", "marigold", "pulses", "பருத்தி", "கடலை", "நிலக்கடலை", "மக்காச்சோளம்", "சோளம்",
               "கரும்பு", "மரவள்ளி", "மஞ்சள்", "கம்பு", "ராகி", "உளுந்து", "பயறு", "மாம்பழம்", "மல்லிகை", "சாமந்தி", "சம்பங்கி",
               "कपास", "मूंगफली", "मक्का", "गन्ना", "हल्दी", "बाजरा", "दाल", "आम"]
# questions whose answer depends on the crop
NEEDS_CROP = re.compile(
    r"fertili[sz]er|manure|urea|\bdap\b|potash|spray|pesticide|medicine|disease|\bpests?\b|insects?|worms?|yellow(ing)? leaves|"
    r"which variety|\bdose\b|\buram\b|marunthu|marundhu|poochi|puchi|\bnoi\b|keeda|keede|dawa|khad|"
    r"உரம்|மருந்து|பூச்சி|நோய்|புழு|தெளிக்க|மஞ்சளா|ரகம்|खाद|दवा|कीड़|रोग|छिड़काव|यूरिया", re.I)
# general questions that are not about one crop: never ask "which crop?"
GENERAL = re.compile(r"organic|chemical|better|which is good|nammalvar|soil test|soil health|subsidy|scheme|price|shop|"
                     r"இயற்கை|ரசாயன|நம்மாழ்வார்|மண் பரிசோதனை|மானியம்|விலை|जैविक|रासायनिक|सब्सिडी|मिट्टी जाँच", re.I)
# topic articles that are about one crop
DOC_CROP = {"paddy_sri": "paddy", "native_paddy_varieties": "paddy", "coconut_cultivation": "coconut",
            "banana_cultivation": "banana", "grapes_cumbum": "grapes", "vegetables_tomato_brinjal": "vegetables"}

S = {
    "which_crop": {"en": "Which crop is this for?", "ta": "இது எந்தப் பயிருக்கு?", "hi": "यह किस फसल के लिए है?"},
    "for_crop": {"en": "For {crop}: ", "ta": "{crop}: ", "hi": "{crop} के लिए: "},
}
DEFAULT_CHOICES = ["paddy", "coconut", "banana", "vegetables", "grapes"]


def crop_named(text: str) -> str | None:
    low = " " + normalize(text).lower() + " "
    for crop, words in CROP_WORDS.items():
        for w in words:
            if (w.isascii() and re.search(rf"\b{re.escape(w)}\b", low)) or (not w.isascii() and w in low):
                return crop
    if any((w.isascii() and re.search(rf"\b{re.escape(w)}\b", low)) or (not w.isascii() and w in low) for w in OTHER_CROPS):
        return "other"
    return None


def needs_crop(text: str) -> bool:
    return bool(NEEDS_CROP.search(text)) and not GENERAL.search(text) and crop_named(text) is None


def topic_crop(topic: dict | None) -> str | None:
    if not topic:
        return None
    for doc_id in topic.get("docs", []):
        if doc_id in DOC_CROP:
            return DOC_CROP[doc_id]
    return None


def crop_label(calendar: dict, crop: str, lang: str) -> str:
    spec = calendar.get("crops", {}).get(crop)
    return t(spec["name"], lang) if spec else crop


def s_(key: str, lang: str, **kw) -> str:
    return t(S[key], lang).format(**kw)
