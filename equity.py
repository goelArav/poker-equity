# Monte Carlo poker equity calculator (Texas Hold'em)
# usage: python equity.py AhKs            -> vs 1 random hand
#        python equity.py AhKs 2h7cJd     -> with a board
#        python equity.py AhKs "" 3       -> vs 3 random hands

import sys
from collections import Counter
from itertools import combinations

import numpy as np

RANKS = "23456789TJQKA"
DECK = [r + s for r in RANKS for s in "cdhs"]


def score(five):
    # turns 5 cards into a tuple, bigger tuple = better hand
    values = sorted([RANKS.index(c[0]) + 2 for c in five], reverse=True)
    flush = len(set(c[1] for c in five)) == 1

    # straight check (A2345 counts, ace is low there)
    if values == [14, 5, 4, 3, 2]:
        values = [5, 4, 3, 2, 1]
    straight = len(set(values)) == 5 and values[0] - values[4] == 4

    # sort by how many of each rank, e.g. full house KKK22 -> [13, 2]
    counts = Counter(values)
    ranks = sorted(counts, key=lambda v: (counts[v], v), reverse=True)
    shape = sorted(counts.values(), reverse=True)

    if straight and flush:   return (8, values[0])
    if shape == [4, 1]:      return (7, *ranks)
    if shape == [3, 2]:      return (6, *ranks)
    if flush:                return (5, *values)
    if straight:             return (4, values[0])
    if shape == [3, 1, 1]:   return (3, *ranks)
    if shape == [2, 2, 1]:   return (2, *ranks)
    if shape == [2, 1, 1, 1]: return (1, *ranks)
    return (0, *values)


def best_hand(seven):
    # just try every 5 card combo out of the 7 (21 of them) and keep the best
    return max(score(c) for c in combinations(seven, 5))


def equity(hand, board=[], opponents=1, trials=5000):
    deck = [c for c in DECK if c not in hand + board]
    results = np.zeros(trials)

    for i in range(trials):
        cards = list(np.random.permutation(deck))

        # finish the board, then give each opponent 2 cards
        full_board = board + cards[:5 - len(board)]
        cards = cards[5 - len(board):]
        opp_hands = [cards[2*j : 2*j + 2] for j in range(opponents)]

        me = best_hand(hand + full_board)
        them = [best_hand(h + full_board) for h in opp_hands]

        if me > max(them):
            results[i] = 1
        elif me == max(them):
            results[i] = 1 / (1 + them.count(me))   # split pot
        # loss stays 0

    eq = results.mean()
    se = results.std(ddof=1) / np.sqrt(trials)   # standard error
    return eq, se


if __name__ == "__main__":
    hand = sys.argv[1] if len(sys.argv) > 1 else "AhKs"
    board = sys.argv[2] if len(sys.argv) > 2 else ""
    opponents = int(sys.argv[3]) if len(sys.argv) > 3 else 1

    # "AhKs" -> ["Ah", "Ks"]
    hand = [hand[i:i+2] for i in range(0, len(hand), 2)]
    board = [board[i:i+2] for i in range(0, len(board), 2)]

    eq, se = equity(hand, board, opponents)
    print(f"hand: {' '.join(hand)}   board: {' '.join(board) or '-'}   opponents: {opponents}")
    print(f"equity: {eq*100:.2f}%  +/- {se*100:.2f}pp")

    # worst case SE is at 50% equity: 0.5 / sqrt(5000) = 0.71pp
    print(f"(max possible SE with 5000 trials: {0.5/np.sqrt(5000)*100:.2f}pp)")
