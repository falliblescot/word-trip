# import standard libraries
import json
import random
from collections import Counter
from pathlib import Path

# import third-party libraries
import requests

WORDLIST_URL = "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english-no-swears.txt"
CACHE_PATH = Path("google-10000-english-no-swears.txt")
OUTPUT_PATH = Path("levels.json")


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


def generate_levels(words: list[str], count: int = 50, wheel_len_range: tuple[int, int] = (5, 6), min_words: int = 5, max_words: int = 8, seed: int | None = None) -> list[dict]:
    rng = random.Random(seed)
    word_counters = {w: Counter(w) for w in words}
    candidates = [w for w in words if wheel_len_range[0] <= len(w) <= wheel_len_range[1]]
    rng.shuffle(candidates)

    levels: list[dict] = []
    used_bases: set[str] = set()
    used_word_sets: set[tuple[str, ...]] = set()

    for base in candidates:
        if len(levels) >= count:
            break
        if base in used_bases:
            continue

        base_counter = word_counters[base]
        matches = [w for w in words if word_counters[w] <= base_counter]
        if len(matches) < min_words:
            continue

        others = [w for w in matches if w != base]
        rng.shuffle(others)
        chosen = [base] + others[: max_words - 1]
        chosen.sort(key=lambda w: (len(w), w))
        chosen_upper = [w.upper() for w in chosen]

        word_set_key = tuple(chosen_upper)
        if word_set_key in used_word_sets:
            continue

        used_bases.add(base)
        used_word_sets.add(word_set_key)

        wheel = list(base.upper())
        rng.shuffle(wheel)

        levels.append(
            {
                "level": len(levels) + 1,
                "base_word": base.upper(),
                "wheel": wheel,
                "words": chosen_upper,
                "bonus_words": sorted(w.upper() for w in matches if w not in chosen),
                "total_possible_matches": len(matches),
            }
        )

    if len(levels) < count:
        raise RuntimeError(f"Only generated {len(levels)}/{count} unique levels; widen wheel_len_range or lower min_words.")

    return levels


def export_levels(levels: list[dict], output_path: Path = OUTPUT_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "count": len(levels),
        "levels": levels,
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


if __name__ == "__main__":
    words = load_words()
    levels = generate_levels(
        words,
        count=50,
        wheel_len_range=(5, 6),
        min_words=5,
        max_words=7,
        seed=42,
    )
    export_levels(levels, OUTPUT_PATH)
    print(f"Exported {len(levels)} deduplicated levels to {OUTPUT_PATH.resolve()}")
