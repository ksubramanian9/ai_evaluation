import math

import pytest

from bankeval import stats as S


def test_wilson_known_values():
    lo, hi = S.wilson(50, 100)
    assert (round(lo, 4), round(hi, 4)) == (0.4038, 0.5962)
    lo, hi = S.wilson(10, 10)
    assert round(lo, 4) == 0.7225 and hi == 1.0
    lo, hi = S.wilson(0, 10)
    assert lo == 0.0 and round(hi, 4) == 0.2775
    assert S.wilson(0, 0) == (0.0, 1.0)


def test_wilson_narrows_with_n():
    w = lambda n: S.wilson(n, n)[0]
    assert w(10) < w(100) < w(1000) < 1.0


def test_kappa():
    assert S.cohen_kappa([1, 0, 1, 0], [1, 0, 1, 0]) == 1.0
    assert S.cohen_kappa([1, 1, 0, 0], [1, 0, 0, 0]) == pytest.approx(0.5)
    assert S.cohen_kappa([1, 1, 1, 1], [1, 1, 1, 1]) == 1.0
    assert abs(S.cohen_kappa([1, 0, 1, 0, 1, 0, 1, 0], [1, 1, 0, 0, 1, 1, 0, 0])) < 1e-9   # agreement at chance
    with pytest.raises(ValueError):
        S.cohen_kappa([1], [1, 0])


def test_bootstrap_is_seeded_and_brackets_the_mean():
    xs = [1.0] * 70 + [0.0] * 30
    a = S.bootstrap_ci(xs, seed=1)
    assert a == S.bootstrap_ci(xs, seed=1) and a != S.bootstrap_ci(xs, seed=2)
    assert a[0] < 0.7 < a[1] and 0.6 < a[0] and a[1] < 0.8
    assert S.bootstrap_ci([1.0] * 20, seed=1) == (1.0, 1.0)


def test_paired_bootstrap_detects_a_real_difference_and_not_a_null_one():
    a = [1.0] * 90 + [0.0] * 10
    b = [1.0] * 70 + [0.0] * 30
    d, lo, hi = S.paired_bootstrap_diff(a, b, seed=3)
    assert d == pytest.approx(0.2) and lo > 0
    d, lo, hi = S.paired_bootstrap_diff(a, a, seed=3)
    assert d == 0 and lo == 0 == hi


def test_pass_at_k_vs_pass_hat_k():
    runs = [[True, True, True], [True, False, True], [False, False, False]]
    assert S.pass_at_k(runs) == pytest.approx(2 / 3)
    assert S.pass_hat_k(runs) == pytest.approx(1 / 3)


def test_percentile_and_confusion():
    assert S.percentile([1, 2, 3, 4], 0.5) == 2.5 and S.percentile([5], 0.95) == 5
    assert math.isnan(S.percentile([], 0.5))
    assert S.confusion([True, True, False, False], [True, False, True, False]) == {"tp": 1, "fp": 1, "fn": 1, "tn": 1}
