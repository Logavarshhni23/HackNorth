"""
Text preprocessing and language detection for Citizen Petitions.
Supports English, Tamil, Hindi, Telugu, and code-mixed (Tanglish/Hinglish) text
while preserving the original text verbatim for database storage.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

try:
    from langdetect import DetectorFactory, detect_langs
    DetectorFactory.seed = 0
except ImportError:  # pragma: no cover
    detect_langs = None

COMMON_ENGLISH_MARKERS = {
    "the", "is", "are", "was", "were", "has", "have", "with", "for", "from",
    "this", "that", "our", "not", "and", "water", "road", "street", "power",
    "garbage", "police", "hospital", "since", "days", "near", "pipeline",
}

SUPPORTED_LANGUAGES = {"en", "ta", "hi", "te", "mixed-ta-en", "mixed-hi-en"}

LANGUAGE_NAMES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "te": "Telugu",
    "mixed-ta-en": "Tanglish (Tamil-English)",
    "mixed-hi-en": "Hinglish (Hindi-English)",
}

TANGLISH_MARKERS = {
    "varala", "irukku", "aagala", "romba", "thanni", "kuppai", "theru",
    "illa", "pannunga", "la", "ah", "vera", "velicham", "saalai",
}

HINGLISH_MARKERS = {
    "nahi", "hai", "mein", "paani", "bijli", "sadak", "kachra", "bahut",
    "raha", "gali", "pe", "din", "se", "kripya", "bada", "gandha",
}


@dataclass
class LanguageDetectionResult:
    language_code: str
    language_name: str
    confidence: float
    is_supported: bool
    script_detected: str


def clean_petition_text(text: str) -> str:
    """Normalize whitespace and Unicode while preserving Indic scripts and punctuation."""
    if not text:
        return ""
    normalized = unicodedata.normalize("NFKC", text)
    # Remove control characters except newlines/tabs
    cleaned = "".join(ch for ch in normalized if unicodedata.category(ch)[0] != "C" or ch in "\n\t ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def detect_language(text: str, language_hint: str | None = None) -> LanguageDetectionResult:
    """
    Detect petition language using Unicode script ranges, code-mixed lexical markers,
    and langdetect statistical fallback.
    """
    cleaned = clean_petition_text(text)
    if not cleaned:
        return LanguageDetectionResult("unknown", "Unknown", 0.0, False, "None")

    # 1. Unicode script detection (deterministic & high accuracy for Indic scripts)
    ta_chars = len(re.findall(r"[\u0B80-\u0BFF]", cleaned))
    hi_chars = len(re.findall(r"[\u0900-\u097F]", cleaned))
    te_chars = len(re.findall(r"[\u0C00-\u0C7F]", cleaned))
    total_alpha = max(len(re.findall(r"[^\W\d_]", cleaned)), 1)

    if ta_chars / total_alpha > 0.20:
        return LanguageDetectionResult("ta", "Tamil", min(0.99, 0.75 + ta_chars / total_alpha), True, "Tamil")
    if hi_chars / total_alpha > 0.20:
        return LanguageDetectionResult("hi", "Hindi", min(0.99, 0.75 + hi_chars / total_alpha), True, "Devanagari")
    if te_chars / total_alpha > 0.20:
        return LanguageDetectionResult("te", "Telugu", min(0.99, 0.75 + te_chars / total_alpha), True, "Telugu")

    # 2. Code-mixed Romanized detection
    tokens = set(re.findall(r"[a-zA-Z]+", cleaned.lower()))
    ta_hits = len(tokens & TANGLISH_MARKERS)
    hi_hits = len(tokens & HINGLISH_MARKERS)

    if ta_hits >= 2:
        return LanguageDetectionResult("mixed-ta-en", "Tanglish (Tamil-English)", 0.82, True, "Latin")
    if hi_hits >= 2:
        return LanguageDetectionResult("mixed-hi-en", "Hinglish (Hindi-English)", 0.82, True, "Latin")

    # 3. Respect explicit hint if user chose Tamil/Hindi/Telugu/English and text is short
    if language_hint and language_hint in SUPPORTED_LANGUAGES and len(cleaned) < 25:
        return LanguageDetectionResult(
            language_hint, LANGUAGE_NAMES.get(language_hint, language_hint), 0.70, True, "Latin"
        )

    # 4. Statistical language detection via langdetect (with English civic safeguard)
    en_hits = len(tokens & COMMON_ENGLISH_MARKERS)
    if en_hits >= 2:
        return LanguageDetectionResult("en", "English", min(0.98, 0.78 + 0.04 * en_hits), True, "Latin")

    if detect_langs is not None and len(cleaned) >= 10:
        try:
            langs = detect_langs(cleaned)
            if langs:
                top = langs[0]
                code = top.lang
                conf = round(float(top.prob), 3)
                is_supp = code in SUPPORTED_LANGUAGES
                name = LANGUAGE_NAMES.get(code, code.upper())
                return LanguageDetectionResult(code, name, conf, is_supp, "Latin")
        except Exception:
            pass

    # Default English if ASCII-dominant
    ascii_letters = len(re.findall(r"[a-zA-Z]", cleaned))
    if ascii_letters / total_alpha > 0.6:
        return LanguageDetectionResult("en", "English", 0.80, True, "Latin")

    return LanguageDetectionResult("unknown", "Unknown", 0.30, False, "Unknown")
