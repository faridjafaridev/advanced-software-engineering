from collections import Counter
from unicodedata import normalize


def analyze_text(text: str) -> tuple[int, int, list[tuple[str, int]]]:
    words: Counter[str] = Counter()
    word_count = 0
    current_word = []

    for character in normalize("NFC", text.casefold()) + " ":
        if character.isalnum():
            current_word.append(character)
        elif current_word:
            word = "".join(current_word)
            words[word] += 1
            word_count += 1
            current_word.clear()

    return word_count, len(text), words.most_common(5)
