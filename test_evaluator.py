# quick sanity checks - run with: python -m pytest  (or just python test_evaluator.py)

from evaluator import best_hand, parse_cards, score_five, FLUSH, FULL_HOUSE, STRAIGHT, STRAIGHT_FLUSH
from equity import simulate


def hand(s):
    return score_five(parse_cards(s))


def test_categories():
    assert hand("AsKsQsJsTs")[0] == STRAIGHT_FLUSH
    assert hand("2c3d4h5sAc") == (STRAIGHT, 5)  # wheel
    assert hand("KhKdKs2c2d")[0] == FULL_HOUSE
    assert hand("2h7h9hJhKh")[0] == FLUSH


def test_ordering():
    assert hand("AhAdKcQs2d") > hand("KhKdAcQs2d")      # higher pair wins
    assert hand("AhAdKcQs3d") > hand("AsAcKdQh2c")      # kicker
    assert hand("6c7d8h9sTc") > hand("2c3d4h5sAc")      # 6-high straight beats the wheel
    assert hand("AhAdKcKs2d") == hand("AsAcKdKh2c")     # same hand, different suits


def test_best_of_seven():
    # board plays: royal flush on the board, everyone chops
    assert best_hand(parse_cards("2c3dAsKsQsJsTs"))[0] == STRAIGHT_FLUSH


def test_known_equities():
    # AA vs KK preflop is about 82/18
    r = simulate(parse_cards("AhAd"), [parse_cards("KhKd")], trials=20000, seed=1)
    assert abs(r["equity"] - 0.82) < 0.015

    # AKs vs QQ is close to a coin flip (~46%)
    r = simulate(parse_cards("AhKh"), [parse_cards("QsQd")], trials=20000, seed=1)
    assert abs(r["equity"] - 0.46) < 0.015

    # river is dealt, so there's nothing random left: equity is exactly 1 or 0
    r = simulate(parse_cards("AhAd"), [parse_cards("KhKd")], board=parse_cards("2c7d9sJc3h"), trials=100)
    assert r["equity"] == 1.0 and r["se"] == 0.0


if __name__ == "__main__":
    test_categories()
    test_ordering()
    test_best_of_seven()
    test_known_equities()
    print("all good")
