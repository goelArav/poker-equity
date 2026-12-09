"""
Monte Carlo equity calculator for Texas Hold'em.

Deals out the rest of the board (and any unknown opponent hands) at random
lots of times and counts how often hero wins. Split pots count as a share,
e.g. a 2-way chop = 0.5 of a win.

    python equity.py AhKs
    python equity.py AhKs --vs QdQc
    python equity.py AhKs --vs QdQc --board 2h7cJd
    python equity.py 8s8d --opponents 3 -n 20000
"""

import argparse
import math
import random

from evaluator import best_hand, full_deck, parse_cards


def simulate(hero, villains=(), board=(), opponents=1, trials=5000, seed=None):
    """
    hero      - our two cards
    villains  - list of known opponent hands (each a list of 2 cards)
    board     - 0, 3, 4 or 5 community cards already out
    opponents - total number of opponents (any not in `villains` get random cards)
    """
    rng = random.Random(seed)
    villains = [list(v) for v in villains]
    opponents = max(opponents, len(villains))

    used = set(hero) | set(board) | {c for v in villains for c in v}
    if len(used) != len(hero) + len(board) + 2 * len(villains):
        raise ValueError("same card appears twice")
    deck = [c for c in full_deck() if c not in used]

    n_random = opponents - len(villains)
    to_deal = 5 - len(board) + 2 * n_random

    results = []  # hero's share of the pot in each trial
    for _ in range(trials):
        dealt = rng.sample(deck, to_deal)

        runout = list(board) + dealt[:5 - len(board)]
        rest = dealt[5 - len(board):]
        opp_hands = villains + [rest[i:i + 2] for i in range(0, 2 * n_random, 2)]

        hero_score = best_hand(hero + runout)
        opp_scores = [best_hand(h + runout) for h in opp_hands]
        best_opp = max(opp_scores)

        if hero_score > best_opp:
            results.append(1.0)
        elif hero_score == best_opp:
            # chop with everyone tied for best
            results.append(1.0 / (1 + opp_scores.count(best_opp)))
        else:
            results.append(0.0)

    equity = sum(results) / trials
    # standard error of the mean of the per-trial shares
    var = sum((x - equity) ** 2 for x in results) / (trials - 1)
    se = math.sqrt(var / trials)
    wins = sum(1 for x in results if x == 1.0)
    ties = sum(1 for x in results if 0 < x < 1)
    return {"equity": equity, "se": se, "win": wins / trials, "tie": ties / trials}


def main():
    p = argparse.ArgumentParser(description="Monte Carlo poker equity (Texas Hold'em)")
    p.add_argument("hand", help="your hole cards, e.g. AhKs")
    p.add_argument("--vs", action="append", default=[], help="a known opponent hand (can repeat)")
    p.add_argument("--board", default="", help="community cards so far, e.g. 2h7cJd")
    p.add_argument("--opponents", type=int, default=1, help="number of opponents (default 1)")
    p.add_argument("-n", "--trials", type=int, default=5000, help="number of simulations (default 5000)")
    p.add_argument("--seed", type=int, default=None)
    args = p.parse_args()

    hero = parse_cards(args.hand)
    villains = [parse_cards(v) for v in args.vs]
    board = parse_cards(args.board) if args.board else []
    if len(hero) != 2 or any(len(v) != 2 for v in villains):
        p.error("hands need exactly 2 cards")
    if len(board) not in (0, 3, 4, 5):
        p.error("board should have 0, 3, 4 or 5 cards")

    r = simulate(hero, villains, board, args.opponents, args.trials, args.seed)

    opps = max(args.opponents, len(villains))
    print(f"{' '.join(hero)} vs {opps} opponent{'s' if opps > 1 else ''}"
          + (f" ({', '.join(' '.join(v) for v in villains)})" if villains else "")
          + (f", board {' '.join(board)}" if board else ""))
    print(f"equity: {100 * r['equity']:.2f}%  (+/- {100 * r['se']:.2f}pp, {args.trials} trials)")
    print(f"win {100 * r['win']:.1f}%  tie {100 * r['tie']:.1f}%")


if __name__ == "__main__":
    main()
