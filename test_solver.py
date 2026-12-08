"""Run with python3 -m unittest -v; deterministic exactness cross-checks."""

import random
import unittest

from main import capacity_dp, meet_in_middle, solve, sparse_dp, value_dp


def brute_force(items, capacity):
    states = [(0, 0)]
    for weight, value in items:
        states += [(w + weight, v + value) for w, v in states]
    return max(v for w, v in states if w <= capacity)


class SolverTests(unittest.TestCase):
    def test_random_all_methods(self):
        rng = random.Random(76125)
        for _ in range(350):
            items = [(rng.randint(1, 25), rng.randint(0, 30))
                     for _ in range(rng.randint(0, 12))]
            capacity = rng.randint(0, 100)
            expected = brute_force(items, capacity)
            usable = [(w, v) for w, v in items if w <= capacity and v > 0]
            for method in (capacity_dp, meet_in_middle, sparse_dp, solve):
                self.assertEqual(method(items, capacity), expected, method.__name__)
            self.assertEqual(value_dp(usable, capacity, sum(v for _, v in usable)),
                             expected)

    def test_large_n_weight_and_value_paths(self):
        rng = random.Random(98)
        for _ in range(80):
            items = [(rng.randint(1, 100), rng.randint(1, 200))
                     for _ in range(50)]
            capacity = rng.randint(100, 500)
            self.assertEqual(solve(items, capacity), capacity_dp(items, capacity))
            # Large, coprime weights exclude capacity DP; values remain small.
            items = [(rng.randint(10**10, 10**11), rng.randint(1, 5))
                     for _ in range(45)]
            capacity = 4 * 10**11
            self.assertEqual(solve(items, capacity), sparse_dp(items, capacity))

    def test_regressions(self):
        # Neither duplicate nor individually dominated items may be discarded.
        self.assertEqual(solve([(2, 5), (3, 4), (100, 1)], 5), 9)
        self.assertEqual(solve([(2, 5)] * 4, 6), 15)
        self.assertEqual(solve([(6, 9), (10, 12), (14, 20)], 25), 32)
        self.assertEqual(solve([(10**12, 10**9)] * 30, 15 * 10**12), 15 * 10**9)
        # Huge dimensions, gcd 1: exercise the MITM selector on 30 items.
        items = [(10**12 + i, 10**9) for i in range(30)]
        self.assertEqual(solve(items, 15 * 10**12 + 200), 15 * 10**9)
        self.assertEqual(solve([(1, 0), (10, 99)], 0), 0)
        self.assertEqual(solve([(1, 10**9)] * 60, 10**18), 60 * 10**9)


if __name__ == '__main__':
    unittest.main()
