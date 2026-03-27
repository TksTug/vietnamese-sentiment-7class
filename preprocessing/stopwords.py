"""Stopword helpers with protected tokens."""

from __future__ import annotations

from typing import Iterable, Optional, Set


DEFAULT_PROTECTED_PREFIXES = (
    "emoji_",
    "EMO_",
    "không_",
    "chưa_",
    "chẳng_",
    "chả_",
)

DEFAULT_PROTECTED_TOKENS = {
    "nhưng",
    "tuy_nhiên",
    "mặc_dù",
    "dù",
    "song",
    "quá",
    "rất",
    "hơi",
    "lắm",
    "cực_kì",
    "siêu",
    "không",
    "chưa",
    "chẳng",
    "chả",
}


def load_stopwords(path: str) -> Set[str]:
    stopwords: Set[str] = set()
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            token = line.strip().lower()
            if token:
                stopwords.add(token)
    return stopwords


def remove_stopwords(
    text: str,
    stopwords: Set[str],
    protected_tokens: Optional[Set[str]] = None,
    protected_prefixes: Iterable[str] = DEFAULT_PROTECTED_PREFIXES,
) -> str:
    """
    Remove stopwords but keep sentiment-critical tokens.
    - Keeps protected tokens (contrast, negations, intensifiers, emoji tokens).
    - Keeps tokens starting with protected prefixes (emoji_, không_, ...).
    - Still supports removing bigram stopwords like 'một_chút' if desired.
    """
    if not text:
        return text

    keep = DEFAULT_PROTECTED_TOKENS.copy()
    if protected_tokens:
        keep |= protected_tokens

    words = text.split()
    result: list[str] = []
    i = 0

    while i < len(words):
        w = words[i]

        if w in keep or any(w.startswith(p) for p in protected_prefixes):
            result.append(w)
            i += 1
            continue

        if i < len(words) - 1:
            bigram = f"{words[i]}_{words[i+1]}"
            if bigram in stopwords and not any(
                bigram.startswith(p) for p in protected_prefixes
            ):
                i += 2
                continue

        if w not in stopwords:
            result.append(w)

        i += 1

    return " ".join(result)
