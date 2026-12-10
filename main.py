#!/usr/bin/env python3
"""0/1 Knapsack Blitz: exact solver, fastest method per case.

Reads one batch from /input/<id>.in (or stdin as a local fallback):
first line T, then per case a line with N and W, then N lines of weight
and value. Writes one line per case holding the maximum achievable
total value within capacity W, to /output/<id>.out (or stdout).

The brief guarantees every case meets at least one of four bounds, so the
solver picks the cheapest exact method for the case at hand:
  (1) all usable items fit -> take them all;
  (2) n <= 30 -> meet in the middle;
  (3) n * W <= 2,000,000 -> DP over capacities;
  (4) n * total value <= 2,000,000 -> DP over values.
A branch-and-bound fallback covers anything outside those bounds.
Standard library only, no network.
"""

import os
import sys
from bisect import bisect_right
from pathlib import Path

WEIGHT_DP_LIMIT = 2_000_000
VALUE_DP_LIMIT = 2_000_000
MITM_LIMIT = 30


def solve_weight_dp(items, W):
    """Max value with capacity W; items are (weight, value) pairs."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        # Downward scan keeps each item used at most once; bind dp locally
        # so the hot loop avoids repeated attribute/global lookups.
        d = dp
        for c in range(W, wi - 1, -1):
            nv = d[c - wi] + vi
            if nv > d[c]:
                d[c] = nv
    return dp[W]


def solve_value_dp(items, W, total_value):
    """Min weight per achievable value; answer is the largest value whose
    minimum weight fits in W."""
    INF = float("inf")
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for wi, vi in items:
        for v in range(total_value, vi - 1, -1):
            nw = dp[v - vi] + wi
            if nw < dp[v]:
                dp[v] = nw
    best = 0
    for v in range(total_value, -1, -1):
        if dp[v] <= W:
            best = v
            break
    return best


def solve_mitm(items, W):
    """Meet in the middle for at most 30 items."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        out = [(0, 0)]
        for wi, vi in part:
            out += [(w + wi, v + vi) for w, v in out if w + wi <= W]
        return out

    # Right half: sort by weight, keep only Pareto-optimal (weight, value).
    right_subs = subsets(right)
    right_subs.sort()
    weights = []
    values = []
    best_v = -1
    for w, v in right_subs:
        if v > best_v:
            weights.append(w)
            values.append(v)
            best_v = v

    best = 0
    for w, v in subsets(left):
        i = bisect_right(weights, W - w) - 1
        if i >= 0:
            total = v + values[i]
            if total > best:
                best = total
    return best


def solve_branch_and_bound(items, W):
    """Exact DFS with a fractional-knapsack upper bound (fallback only:
    the brief's four bounds should always select a faster method)."""
    items = sorted(items, key=lambda p: p[1] / p[0], reverse=True)
    n = len(items)
    # Suffix sums of values for a cheap bound.
    suffix_value = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_value[i] = suffix_value[i + 1] + items[i][1]

    best = 0
    stack = [(0, 0, 0)]  # index, weight so far, value so far
    while stack:
        i, w, v = stack.pop()
        if v > best:
            best = v
        if i >= n:
            continue
        # Fractional bound on the remaining items.
        bound = v
        cap = W - w
        for j in range(i, n):
            wj, vj = items[j]
            if wj <= cap:
                bound += vj
                cap -= wj
            else:
                # Ceiling division: the bound must stay an upper bound on
                # the branch's best completion, so never round the
                # fractional part down (a floored bound can prune the
                # optimum).
                bound += (vj * cap + wj - 1) // wj
                break
        if bound <= best:
            continue
        wi, vi = items[i]
        if w + wi <= W:
            stack.append((i + 1, w + wi, v + vi))
        stack.append((i + 1, w, v))
    return best


def solve_case(items, W):
    """items are (weight, value) pairs already filtered to usable ones."""
    if not items or W <= 0:
        return 0
    total_weight = sum(w for w, _ in items)
    if total_weight <= W:
        return sum(v for _, v in items)
    n = len(items)
    if n <= MITM_LIMIT:
        return solve_mitm(items, W)
    if n * W <= WEIGHT_DP_LIMIT:
        return solve_weight_dp(items, W)
    total_value = sum(v for _, v in items)
    if n * total_value <= VALUE_DP_LIMIT:
        return solve_value_dp(items, W, total_value)
    return solve_branch_and_bound(items, W)


def solve_batch(data):
    """Solve one batch: data holds T, then per case N and W plus N lines
    of weight and value. Returns the answer lines."""
    if not data:
        return []
    t = data[0]
    pos = 1
    out = []
    for _ in range(t):
        n, W = data[pos], data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            w, v = data[pos], data[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    return out


def find_cases(input_dir):
    """Locate the case files: /input/<id>.in on the grader, or the local
    process driver's MAKEFUN_INPUT_DIR stand-in. /input wins when it
    holds cases, so a stray environment value can never divert the run
    to an empty directory (which would fall through to closed stdin and
    write no output at all). Accepts a lone file, and any file when no
    *.in is present."""
    for cand in ("/input", input_dir):
        if not cand:
            continue
        p = Path(cand)
        if p.is_file():
            return [p]
        if p.is_dir():
            files = sorted(p.glob("*.in"))
            if not files:
                files = sorted(f for f in p.iterdir() if f.is_file())
            if files:
                return files
    return []


def run_file_mode(input_dir, output_dir):
    """Grading protocol: read every /input/<id>.in, write /output/<id>.out.
    Returns True when at least one case file was handled. No chmod calls:
    the grading sandbox may mount /output owned by another user, where
    chmod raises and the whole run would die before writing anything."""
    cases = find_cases(input_dir)
    if not cases:
        return False
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    for case_file in cases:
        data = list(map(int, case_file.read_bytes().split()))
        answers = solve_batch(data)
        dest = out_path / (case_file.stem + ".out")
        dest.write_text("\n".join(answers) + ("\n" if answers else ""),
                        encoding="utf-8")
    return True


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if run_file_mode(input_dir, output_dir):
        return
    # Local fallback: batch on stdin, answers on stdout.
    data = list(map(int, sys.stdin.buffer.read().split()))
    answers = solve_batch(data)
    sys.stdout.write("\n".join(answers) + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
