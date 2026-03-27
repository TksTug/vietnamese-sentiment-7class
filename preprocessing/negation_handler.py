"""Handle Vietnamese negation patterns."""

from __future__ import annotations

import re
from typing import Iterable, Sequence


BREAKERS = {"nhưng", "tuy", "tuy_nhiên", "mà", "mặc_dù", "dù", "song"}
PUNCT_TOKENS = {",", ".", "!", "?"}
PUNCT_BREAK_RE = re.compile(r"[.!?]")


def process_negations(
    text: str,
    negation_prefixes: Iterable[str],
    negative_indicators: Iterable[str],
) -> str:
    words: Sequence[str] = text.split()
    prefixes = set(negation_prefixes)
    indicators = set(negative_indicators)

    result: list[str] = []
    i = 0

    while i < len(words):
        w = words[i]

        if w in PUNCT_TOKENS:
            i += 1
            continue

        if i + 2 < len(words) and w == "không" and words[i + 1] == "có":
            result.append(f"{w}_{words[i+1]}_{words[i+2]}")
            i += 3
            continue

        if i + 1 < len(words) and w in prefixes and words[i + 1] not in PUNCT_TOKENS:
            combined = [f"{w}_{words[i+1]}"]
            i += 2

            while i < len(words):
                if words[i] in BREAKERS or PUNCT_BREAK_RE.search(words[i]):
                    break
                if (
                    words[i] == ","
                    and i + 1 < len(words)
                    and words[i + 1] not in PUNCT_TOKENS
                ):
                    combined.append(f"{w}_{words[i+1]}")
                    i += 2
                else:
                    break

            result.extend(combined)
            continue

        if i + 1 < len(words) and w in indicators and words[i + 1] not in PUNCT_TOKENS:
            result.append(f"{w}_{words[i+1]}")
            i += 2
            continue

        result.append(w)
        i += 1

    return " ".join(result)
