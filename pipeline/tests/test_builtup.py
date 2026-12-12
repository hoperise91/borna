import numpy as np

from borna.builtup import stretches


def km(n: int) -> np.ndarray:
    return np.arange(n) * 0.02  # a sample every 20 m


def test_one_village():
    inside = np.zeros(100, bool)
    inside[30:60] = True
    ((f, t),) = stretches(inside, km(100))
    assert abs(f - 0.59) < 0.011 and abs(t - 1.19) < 0.011


def test_small_gap_closed():
    inside = np.zeros(100, bool)
    inside[10:30] = True
    inside[40:60] = True  # 200 m of fields between two rows of houses
    assert len(stretches(inside, km(100))) == 1


def test_wide_gap_kept_apart():
    inside = np.zeros(200, bool)
    inside[10:30] = True
    inside[60:80] = True  # 600 m apart: two villages
    assert len(stretches(inside, km(200))) == 2


def test_short_cluster_dropped():
    inside = np.zeros(100, bool)
    inside[40:44] = True  # 80 m: a farm by the road, not a built-up area
    assert stretches(inside, km(100)) == []
