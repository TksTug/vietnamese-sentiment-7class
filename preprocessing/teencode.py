"""Teencode normalization helpers."""

from __future__ import annotations

import csv
import string
from typing import Dict, Iterable


def _pick_field(row: Dict[str, str], keys: Iterable[str]) -> str | None:
    for key in keys:
        if key in row:
            return row.get(key)
    lower_keys = {key.lower() for key in keys}
    for key, value in row.items():
        if key.lower() in lower_keys:
            return value
    return None


def load_teencode_dict(path: str) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    with open(path, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            teencode = _pick_field(row, ["Teencode", "teencode", "Column1"])
            meaning = _pick_field(row, ["Meaning", "meaning", "Column2"])
            if not teencode or not meaning:
                values = [value for value in row.values() if value is not None]
                if len(values) >= 2:
                    teencode = teencode or values[0]
                    meaning = meaning or values[1]
            if not teencode or not meaning:
                continue
            teencode = teencode.strip().lower()
            meaning = meaning.strip().lower()
            if teencode in {"teencode", "column1"} or meaning in {"meaning", "column2"}:
                continue
            mapping[teencode] = meaning
    return mapping


def normalize_teencode(text: str, teencode_dict: Dict[str, str]) -> str:
    words = text.split()
    converted: list[str] = []
    for word in words:
        core = word.strip(string.punctuation)
        if core in teencode_dict:
            new_word = word.replace(core, teencode_dict[core]).replace(" ", "_")
            converted.append(new_word)
        else:
            converted.append(word)
    return " ".join(converted)
