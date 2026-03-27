"""Combine specific keywords with their followers."""


def process_special_word(text: str, special_word: str = "") -> str:
    if not special_word:
        return text

    words = text.split()
    if special_word not in words:
        return text

    result: list[str] = []
    i = 0
    while i < len(words):
        word = words[i]
        if word == special_word and i + 1 < len(words):
            combined = f"{word}_{words[i+1]}"
            result.append(combined)
            i += 2
        else:
            result.append(word)
            i += 1

    return " ".join(result)
