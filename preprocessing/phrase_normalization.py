"""Normalize multi-word phrases using a CSV dictionary."""

from __future__ import annotations

import csv
from typing import Dict, Iterable, Tuple


def _pick_field(row: Dict[str, str], keys: Iterable[str]) -> str | None:
    for key in keys:
        if key in row:
            return row.get(key)
    lower_keys = {key.lower() for key in keys}
    for key, value in row.items():
        if key.lower() in lower_keys:
            return value
    return None


def load_phrase_normalization_dict(path: str) -> Dict[str, str]:
    rules: Dict[str, str] = {}
    with open(path, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            phrase = _pick_field(row, ["Phrase", "phrase"])
            normalized = _pick_field(row, ["Normalized", "normalized"])
            if not phrase or not normalized:
                values = [value for value in row.values() if value is not None]
                if len(values) >= 2:
                    phrase = phrase or values[0]
                    normalized = normalized or values[1]
            if not phrase or not normalized:
                continue
            phrase = " ".join(phrase.strip().lower().split())
            normalized = "_".join(normalized.strip().lower().split())
            if phrase in {"phrase", "normalized"} or normalized == "normalized":
                continue
            rules[phrase] = normalized
    return rules


def _build_candidate_map(
    phrase_rules: Dict[str, str],
) -> Dict[str, list[Tuple[int, Tuple[str, ...], str]]]:
    candidates: Dict[str, list[Tuple[int, Tuple[str, ...], str]]] = {}
    for phrase, normalized in phrase_rules.items():
        tokens = tuple(phrase.split())
        if not tokens:
            continue
        candidates.setdefault(tokens[0], []).append((len(tokens), tokens, normalized))
    for token, items in candidates.items():
        items.sort(key=lambda item: item[0], reverse=True)
    return candidates


def normalize_phrases_in_text(text: str, phrase_rules: Dict[str, str]) -> str:
    if not text or not phrase_rules:
        return text

    tokens = text.split()
    if not tokens:
        return text

    candidates = _build_candidate_map(phrase_rules)
    result: list[str] = []
    i = 0

    while i < len(tokens):
        token = tokens[i]
        matched = None
        matched_len = 0

        for length, phrase_tokens, normalized in candidates.get(token, []):
            end = i + length
            if end <= len(tokens) and tuple(tokens[i:end]) == phrase_tokens:
                matched = normalized
                matched_len = length
                break

        if matched:
            result.append(matched)
            i += matched_len
        else:
            result.append(token)
            i += 1

    return " ".join(result)
