# import standard libraries
import random
from collections import Counter
from pathlib import Path

# import third-party libraries
import requests

WORDLIST_URL = "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english-no-swears.txt"
CACHE_PATH = Path("google-10000-english-no-swears.txt")


def load_words(min_len: int = 4, max_len: int = 7) -> list[str]:
    if not CACHE_PATH.exists():
        resp = requests.get(WORDLIST_URL, timeout=15)
        resp.raise_for_status()
        CACHE_PATH.write_text(resp.text, encoding="utf-8")

    words: list[str] = []
    seen: set[str] = set()
    for line in CACHE_PATH.read_text(encoding="utf-8").splitlines():
        w = line.strip().lower()
        if w.isalpha() and min_len <= len(w) <= max_len and w not in seen:
            seen.add(w)
            words.append(w)
    return words


def generate_level(words: list[str], wheel_len_range: tuple[int, int] = (5, 6), min_words: int = 5, max_words: int = 8, seed: int | None = None) -> dict:
    rng = random.Random(seed)
    word_counters = {w: Counter(w) for w in words}
    candidates = [w for w in words if wheel_len_range[0] <= len(w) <= wheel_len_range[1]]
    rng.shuffle(candidates)

    for base in candidates:
        base_counter = word_counters[base]
        matches = [w for w in words if word_counters[w] <= base_counter]
        if len(matches) >= min_words:
            # Keep the base word, then fill with a mix of lengths like Word Trip
            others = [w for w in matches if w != base]
            rng.shuffle(others)
            chosen = [base] + others[: max_words - 1]
            chosen.sort(key=lambda w: (len(w), w))

            wheel = list(base.upper())
            rng.shuffle(wheel)
            return {
                "base_word": base.upper(),
                "wheel": wheel,
                "words": [w.upper() for w in chosen],
                "total_possible_matches": len(matches),
            }

    raise RuntimeError("No level met the criteria; widen wheel_len_range or lower min_words.")


if __name__ == "__main__":
    words = load_words()
    level = generate_level(words, wheel_len_range=(5, 6), min_words=5, max_words=7)
    print(f"Wheel: {' '.join(level['wheel'])} (base: {level['base_word']})")
    print(f"Puzzle words ({len(level['words'])}/{level['total_possible_matches']}): {level['words']}")
