# Hand evaluator for Texas Hold'em.
# Cards are strings like "As", "Td", "7h". Hands get turned into a tuple
# (category, tiebreakers...) so that comparing two tuples with > / == just works.

from collections import Counter
from itertools import combinations

RANKS = "23456789TJQKA"
SUITS = "cdhs"
RANK_VALUE = {r: i + 2 for i, r in enumerate(RANKS)}  # 2..14

# hand categories, higher is better
HIGH_CARD, PAIR, TWO_PAIR, TRIPS, STRAIGHT, FLUSH, FULL_HOUSE, QUADS, STRAIGHT_FLUSH = range(9)
CATEGORY_NAMES = ["high card", "pair", "two pair", "three of a kind", "straight",
                  "flush", "full house", "four of a kind", "straight flush"]


def full_deck():
    return [r + s for r in RANKS for s in SUITS]


def parse_cards(text):
    """'AhKs' -> ['Ah', 'Ks']. Spaces/commas are fine too."""
    text = text.replace(" ", "").replace(",", "")
    if len(text) % 2:
        raise ValueError(f"can't parse cards from '{text}'")
    cards = [text[i].upper() + text[i + 1].lower() for i in range(0, len(text), 2)]
    for c in cards:
        if c[0] not in RANKS or c[1] not in SUITS:
            raise ValueError(f"'{c}' isn't a card")
    return cards


def straight_high(values):
    """Top card of a straight in this set of rank values, or None."""
    v = set(values)
    if 14 in v:
        v.add(1)  # ace can play low (A-2-3-4-5)
    for top in range(14, 4, -1):
        if all(top - k in v for k in range(5)):
            return top
    return None


def score_five(cards):
    values = sorted((RANK_VALUE[c[0]] for c in cards), reverse=True)
    is_flush = len({c[1] for c in cards}) == 1
    top = straight_high(values)

    if is_flush and top:
        return (STRAIGHT_FLUSH, top)

    # group by rank: biggest groups first, then higher rank first
    counts = Counter(values)
    groups = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)
    shape = [n for _, n in groups]
    ordered = [v for v, _ in groups]

    if shape == [4, 1]:
        return (QUADS, *ordered)
    if shape == [3, 2]:
        return (FULL_HOUSE, *ordered)
    if is_flush:
        return (FLUSH, *values)
    if top:
        return (STRAIGHT, top)
    if shape == [3, 1, 1]:
        return (TRIPS, *ordered)
    if shape == [2, 2, 1]:
        return (TWO_PAIR, *ordered)
    if shape == [2, 1, 1, 1]:
        return (PAIR, *ordered)
    return (HIGH_CARD, *values)


def best_hand(cards):
    """Best 5-card score out of 5-7 cards (just tries all 21 combos for 7)."""
    return max(score_five(combo) for combo in combinations(cards, 5))
