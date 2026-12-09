# poker-equity

Works out your equity (chance of winning) in Texas Hold'em using a Monte Carlo simulation. Everything is in `equity.py`.

## Running it

```
pip install numpy

python equity.py AhKs              # AK vs 1 random hand
python equity.py AhKs 2h7cJd       # with a flop
python equity.py AhKs "" 3         # vs 3 random hands
```

```
hand: Ah Ks   board: -   opponents: 1
equity: 65.53%  +/- 0.67pp
```

## How it works

For each of the 5,000 trials it:
1. shuffles the cards that are left
2. deals the rest of the board, plus 2 cards to each opponent
3. finds everyone's best 5-card hand out of their 7 cards
4. scores 1 for a win, 0 for a loss, and 1/2 for a two-way split, etc.

Equity is the average score over all the trials.

To compare hands, each one gets turned into a tuple, e.g. two pair kings and fives with a jack kicker = `(2, 13, 5, 11)`. Then Python can just check which tuple is bigger.

## Standard error

The result is an estimate, so it comes with a standard error:

SE = std / √n

Each trial scores between 0 and 1, so the std can't be more than 0.5. With n = 5000 that gives at most 0.5 / √5000 ≈ **0.71 percentage points**. More trials = more accurate, but it's a square root, so 4x the trials only halves the error.

Quick sanity check: AA vs a random hand should be about 85%, and it gets 85.3% with 20,000 trials.
