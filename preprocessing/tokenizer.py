"""Wrapper around ViTokenizer."""

from pyvi import ViTokenizer


def tokenize(text: str) -> str:
    return ViTokenizer.tokenize(text)
