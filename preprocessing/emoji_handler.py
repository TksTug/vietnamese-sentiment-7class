"""Emoji and emoticon normalization helpers."""

from __future__ import annotations

import re

import emoji

ENJOYMENT_EMOJI = {
    "❤",
    "❤️",
    "♥",
    "💙",
    "💚",
    "💛",
    "💜",
    "🧡",
    "💕",
    "💖",
    "💗",
    "💓",
    "💞",
    "💝",
    "💘",
    "💟",
    "👍",
    "👌",
    "👏",
    "😀",
    "😃",
    "😄",
    "😁",
    "😆",
    "😅",
    "😂",
    "🤣",
    "😊",
    "😇",
    "🙂",
    "🙃",
    "😉",
    "😍",
    "🥰",
    "😋",
    "😜",
    "😝",
    "😛",
    "😎",
    "🤗",
    "😌",
}

ANGER_EMOJI = {
    "😡",
    "😠",
    "🤬",
    "😤",
}

SADNESS_EMOJI = {
    "😞",
    "😔",
    "😟",
    "😕",
    "🙁",
    "☹",
    "😢",
    "😭",
    "😩",
    "😫",
    "😣",
}

FEAR_EMOJI = {
    "😨",
    "😰",
    "😱",
}

SURPRISE_EMOJI = {
    "😮",
    "😯",
    "😲",
}

DISGUST_EMOJI = {
    "🤢",
    "🤮",
    "😖",
}

ENJOYMENT_TOKEN = "emoji_enjoyment"
ANGER_TOKEN = "emoji_anger"
SADNESS_TOKEN = "emoji_sadness"
FEAR_TOKEN = "emoji_fear"
SURPRISE_TOKEN = "emoji_surprise"
DISGUST_TOKEN = "emoji_disgust"
OTHER_TOKEN = "emoji_other"

EMOTICON_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r":-?\)+"), ENJOYMENT_TOKEN),
    (re.compile(r":-?d+", flags=re.IGNORECASE), ENJOYMENT_TOKEN),
    (re.compile(r"(?<!\w)x-?d+(?!\w)", flags=re.IGNORECASE), ENJOYMENT_TOKEN),
    (re.compile(r"<3"), ENJOYMENT_TOKEN),
    (re.compile(r":'\)+"), SADNESS_TOKEN),
    (re.compile(r":-?\(+"), SADNESS_TOKEN),
    (re.compile(r":'?-?\(+"), SADNESS_TOKEN),
    (re.compile(r"(?<!\w)t[-_]?t+(?!\w)", flags=re.IGNORECASE), SADNESS_TOKEN),
    (re.compile(r":-?o+", flags=re.IGNORECASE), SURPRISE_TOKEN),
    (re.compile(r">:-?\(+"), ANGER_TOKEN),
]


def _replace_emoticons(text: str) -> str:
    for pattern, token in EMOTICON_PATTERNS:
        text = pattern.sub(f" {token} ", text)
    return text


def process_emojis(text: str, keep_unknown: bool = False) -> str:
    if not text:
        return text

    text = _replace_emoticons(text)

    def replace_emoji(char: str, data: dict) -> str:
        if char in ENJOYMENT_EMOJI:
            return f" {ENJOYMENT_TOKEN} "
        if char in DISGUST_EMOJI:
            return f" {DISGUST_TOKEN} "
        if char in ANGER_EMOJI:
            return f" {ANGER_TOKEN} "
        if char in SURPRISE_EMOJI:
            return f" {SURPRISE_TOKEN} "
        if char in SADNESS_EMOJI:
            return f" {SADNESS_TOKEN} "
        if char in FEAR_EMOJI:
            return f" {FEAR_TOKEN} "
        return f" {OTHER_TOKEN} " if keep_unknown else " "

    text = emoji.replace_emoji(text, replace=replace_emoji)
    text = re.sub(r"\s+", " ", text).strip()
    return text
