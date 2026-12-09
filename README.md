# makefun-knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/hao1853124-star/makefun-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/hao1853124-star/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty. An exact 0/1 knapsack solver in Python 3.13, standard library only. It reads each batch of cases from `/input/<id>.in` (or stdin as a local fallback) and writes the maximum achievable value per case to `/output/<id>.out`.

Per case it picks the cheapest exact method the brief guarantees exists: take-all when everything fits, meet-in-the-middle for n ≤ 30, DP over capacities when n·W ≤ 2,000,000, DP over values when n·total-value ≤ 2,000,000, with an exact branch-and-bound fallback. Local grade: 100/100 on the four public examples (ex1-brief, ex2-brief, ex3-edges, p1-practice), plus 150 randomized cases verified against brute force.

## Run it

```sh
python3 main.py < cases.in
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=234cmxr3&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
