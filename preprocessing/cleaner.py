"""Utilities for basic text normalization/cleaning."""

import html
import re
import string
import unicodedata
from typing import Iterable

_EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_HTML_TAG_PATTERN = re.compile(r"<[^>]+>")
_URL_PATTERN = re.compile(r"http\S+|www\S+|https\S+", flags=re.MULTILINE)


def _punctuation_table(keep: str = "") -> dict[int, str]:
    # keep underscore so we can preserve tokens like "giao_hang"
    keep_set = set(keep) | {"_"}
    return str.maketrans({p: " " for p in string.punctuation if p not in keep_set})


def _separate_punctuation(text: str, punctuation: str) -> str:
    if not punctuation:
        return text
    return re.sub(rf"([{re.escape(punctuation)}])", r" \1 ", text)


def clean_text(text: str, keep_punct: str = "") -> str:
    """Lowercase, drop HTML/urls/emails/punctuation and collapse whitespace."""
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("_x000D_", " ")
    text = html.unescape(text)
    text = _HTML_TAG_PATTERN.sub(" ", text)
    text = text.lower()
    text = _URL_PATTERN.sub("", text)
    text = _EMAIL_PATTERN.sub("", text)
    text = re.sub(r"(\d+)\s+([^\d\s]+)", r"\1_\2", text)
    if keep_punct:
        text = _separate_punctuation(text, keep_punct)
    text = text.translate(_punctuation_table(keep_punct))
    text = re.sub(r"\s+", " ", text).strip()
    return text


PROTECTED_REPEAT_PREFIXES = (
    "emoji_",
    "EMO_",
    "không_",
    "chưa_",
    "chẳng_",
    "chả_",
)


def _remove_tail_repeat(word: str) -> str:
    return re.sub(r"(.)\1{1,}$", r"\1", word)


def normalize_repeated_chars(text: str) -> str:
    """Limit repeated tail characters in every token."""
    tokens: Iterable[str] = text.split()
    normalized: list[str] = []
    for token in tokens:
        if "_" in token or token.startswith(PROTECTED_REPEAT_PREFIXES):
            normalized.append(token)
        else:
            normalized.append(_remove_tail_repeat(token))
    return " ".join(normalized)
