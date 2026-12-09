# poker-equity

Monte Carlo equity calculator for Texas Hold'em, written in Python with no external libraries.

You give it your hole cards, plus optionally a board and/or your opponents' hands. It deals out the unknown cards at random 5,000 times and tells you how often you win.

```
$ python equity.py AhKs --vs QdQc --board 2h7cJd
Ah Ks vs 1 opponent (Qd Qc), board 2h 7c Jd
equity: 22.92%  (+/- 0.59pp, 5000 trials)
win 22.9%  tie 0.0%
```

## Usage

```
python equity.py AhKs                          # vs one random hand, preflop
python equity.py AhKs --vs QdQc                # vs a specific hand
python equity.py AhKs --vs QdQc --board 2h7cJd # on a flop
python equity.py 8s8d --opponents 3            # you + 3 others
python equity.py 8s8d --vs AhKh --opponents 2  # one known hand + one random
python equity.py AhKs -n 50000                 # more trials
```

Cards are rank + suit: `A K Q J T 9 ... 2` and `c d h s`.

## How it works

Each trial:

1. Shuffle the cards that aren't known yet.
2. Deal the rest of the board, and two cards to any opponent whose hand we don't know.
3. Score everyone's best 5-card hand from their 7 cards.
4. Record hero's share of the pot: 1 for a win, 0 for a loss, 1/k for a k-way split.

Equity is just the average of those shares.

**Hand evaluation** (`evaluator.py`): each 5-card hand gets turned into a tuple like `(category, tiebreakers...)`. For example, two pair, kings and fives with a jack kicker becomes `(2, 13, 5, 11)`, so comparing hands is just comparing tuples. For 7 cards it tries all 21 five-card combos and keeps the best. That isn't the fastest way to do it, but it's easy to check it's right.

## Why 5,000 trials

Each trial gives a share between 0 and 1, so the standard error of the estimate is

    SE = σ / √n,   with σ ≤ 0.5

which gives SE ≤ 0.5 / √5000 ≈ 0.71 percentage points in the worst case (a 50/50 spot). In practice it's usually a bit lower, around 0.6pp. 5,000 trials runs in about a second, which felt like a good trade-off. If you need it tighter, use `-n`: quadrupling the trials halves the error.

The script prints the actual SE from the sample, so you can see how sure it is.

## Checking it's right

```
python test_evaluator.py
```

This checks hand rankings (wheel straights, kickers, split pots) and a few well-known matchups: AA vs KK should come out around 82%, and AKs vs QQ around 46%.

## Next

- Hand-range opponents (e.g. "top 15%") instead of just random or exact hands
- A faster evaluator (lookup tables) so it can run way more trials
- The ML part: training a model to predict equity directly, so it doesn't have to simulate every time
