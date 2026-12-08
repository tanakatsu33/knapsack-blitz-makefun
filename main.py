"""Exact adaptive 0/1 knapsack; Python standard library only."""

from bisect import bisect_right
from math import gcd
import os
from pathlib import Path


DP_WORK_LIMIT = 2_000_000


def capacity_dp(items, capacity):
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for limit in range(capacity, weight - 1, -1):
            candidate = dp[limit - weight] + value
            if candidate > dp[limit]:
                dp[limit] = candidate
    return dp[capacity]


def value_dp(items, capacity, total_value):
    infinity = capacity + 1
    dp = [infinity] * (total_value + 1)
    dp[0] = 0
    reached = 0
    for weight, value in items:
        for score in range(reached, -1, -1):
            candidate = dp[score] + weight
            target = score + value
            if candidate < dp[target]:
                dp[target] = candidate
        reached += value
    for score in range(total_value, -1, -1):
        if dp[score] <= capacity:
            return score
    return 0


def subsets(items, capacity):
    states = [(0, 0)]
    for weight, value in items:
        states += [(w + weight, v + value) for w, v in states
                   if w + weight <= capacity]
    return states


def meet_in_middle(items, capacity):
    middle = len(items) // 2
    right = subsets(items[middle:], capacity)
    right.sort()
    weights = []
    values = []
    best = -1
    for weight, value in right:
        if value > best:
            weights.append(weight)
            values.append(value)
            best = value
    answer = 0
    for weight, value in subsets(items[:middle], capacity):
        index = bisect_right(weights, capacity - weight) - 1
        candidate = value + values[index]
        if candidate > answer:
            answer = candidate
    return answer


def sparse_dp(items, capacity):
    # Merge the old frontier with its shifted copy, pruning dominated states.
    frontier = [(0, 0)]
    for weight, value in items:
        shifted = [(w + weight, v + value) for w, v in frontier
                   if w + weight <= capacity]
        merged = []
        i = j = 0
        best = -1
        while i < len(frontier) or j < len(shifted):
            if j == len(shifted) or (i < len(frontier)
                                    and frontier[i][0] < shifted[j][0]):
                w, v = frontier[i]
                i += 1
            elif i == len(frontier) or shifted[j][0] < frontier[i][0]:
                w, v = shifted[j]
                j += 1
            else:
                w = frontier[i][0]
                v = max(frontier[i][1], shifted[j][1])
                i += 1
                j += 1
            if v > best:
                merged.append((w, v))
                best = v
        frontier = merged
    return frontier[-1][1]


def solve(items, capacity):
    items = [(w, v) for w, v in items if w <= capacity and v > 0]
    total_weight = sum(w for w, _ in items)
    total_value = sum(v for _, v in items)
    if total_weight <= capacity:
        return total_value
    # Every attainable weight is a multiple of this divisor. Flooring the
    # capacity after division preserves feasibility and can shrink DP greatly.
    divisor = 0
    for weight, _ in items:
        divisor = gcd(divisor, weight)
        if divisor == 1:
            break
    if divisor > 1:
        items = [(w // divisor, v) for w, v in items]
        capacity //= divisor
        total_weight //= divisor
    n = len(items)
    choices = []
    if n * capacity <= DP_WORK_LIMIT:
        choices.append((n * (capacity + 1) - total_weight, 'weight'))
    if n * total_value <= DP_WORK_LIMIT:
        # Ascending values minimize the sum of processed prefix lengths.
        value_items = sorted(items, key=lambda item: item[1])
        prefix = 0
        work = 0
        for _, value in value_items:
            work += prefix + 1
            prefix += value
        choices.append((work * 1.15 + n * n.bit_length() * 0.1, 'value'))
    if n <= 30:
        half = (n + 1) // 2
        choices.append(((1 << half) * (3 + half * 0.35), 'mitm'))
    if not choices:
        return sparse_dp(items, capacity)
    method = min(choices)[1]
    if method == 'weight':
        return capacity_dp(items, capacity)
    if method == 'value':
        return value_dp(value_items, capacity, total_value)
    return meet_in_middle(items, capacity)


def run():
    input_dir = Path(os.environ.get('MAKEFUN_INPUT_DIR', '/input'))
    output_dir = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    inputs = list(input_dir.glob('*.in'))
    if len(inputs) != 1:
        raise ValueError('Expected exactly one .in file in input directory')
    source = inputs[0]
    numbers = iter(map(int, source.read_bytes().split()))
    answers = []
    for _ in range(next(numbers)):
        n, capacity = next(numbers), next(numbers)
        items = [(next(numbers), next(numbers)) for _ in range(n)]
        answers.append(str(solve(items, capacity)))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / (source.stem + '.out')).write_text(
        '\n'.join(answers) + '\n', encoding='ascii')


if __name__ == '__main__':
    run()
