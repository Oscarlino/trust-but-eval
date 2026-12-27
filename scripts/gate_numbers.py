"""Reproduce every figure the guide gives about the gate.

Run:  python3 scripts/gate_numbers.py     (standard library only, a few minutes)

Assumptions:
- Runs are independent, and each case has a fixed true pass rate.
- A change that is "1 point worse" lowers every case's pass rate by 0.01.
- Simulated figures use a fixed seed. They move slightly with another seed.
"""

import random
from bisect import bisect_left
from math import comb, sqrt

CASES = 40


def at_most(n, k, p):
    """Chance of at most k passes in n runs when the true pass rate is p."""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def mean(values):
    return sum(values) / len(values)


def runs(rates, n):
    """Passes per case after n runs of each case."""
    return [sum(random.random() < p for _ in range(n)) for p in rates]


def worse(rates, points):
    return [max(0.0, p - points / 100) for p in rates]


MIXES = {
    "all cases 80%": [0.8] * CASES,
    "all cases 90%": [0.9] * CASES,
    "32 cases 99%, 8 cases 60%": [0.99] * 32 + [0.6] * 8,
}


# --- The old rules -----------------------------------------------------------

def old_regression_block(p):
    """Fewer than 4 of 5, then 15 more runs; block if fewer than 16 of 20."""
    total = 0.0
    for first in range(4):
        chance = comb(5, first) * p**first * (1 - p) ** (5 - first)
        total += chance * at_most(15, 15 - first, p)
    return total


def old_drift(rates, fixed, trials=2000, changes=20, n=5):
    """Old soft gate: accept unless the score falls more than max-min."""
    accepted, lost = 0, 0.0
    for _ in range(trials):
        current = rates
        ref = [mean(runs(current, 1)) for _ in range(n)]
        for _ in range(changes):
            new = worse(current, 1)
            got = [mean(runs(new, 1)) for _ in range(n)]
            if mean(got) >= mean(ref) - (max(ref) - min(ref)) - 1e-9:
                current, accepted = new, accepted + 1
                if not fixed:
                    ref = got
        lost += mean(rates) - mean(current)
    return accepted / (changes * trials), 100 * lost / trials


# --- The new soft gate -------------------------------------------------------

def formula_band(ref, cand, n):
    """Fast approximation of the shuffle band, used for long simulations."""
    variance = 0.0
    for a, b in zip(ref, cand):
        k = a + b
        variance += k * (2 * n - k) / (4 * (2 * n - 1)) * 4 / n**2
    return 1.645 * sqrt(variance) / len(ref)


def shuffle_band(ref, cand, n, shuffles):
    """The real rule: deal each case's runs again, keep the 95th drop."""
    totals = [0] * shuffles
    for a, b in zip(ref, cand):
        k = a + b
        if k in (0, 2 * n):
            continue
        cdf, seen = [], 0
        for i in range(n + 1):
            seen += comb(k, i) * comb(2 * n - k, n - i)
            cdf.append(seen / comb(2 * n, n))
        for s in range(shuffles):
            first = bisect_left(cdf, random.random())
            totals[s] += first - (k - first)  # "reference" minus "candidate"
    totals.sort()
    return totals[int(0.95 * shuffles) - 1] / (n * len(ref))


def verdict(ref, cand, n, worth, band):
    drop = (sum(ref) - sum(cand)) / (n * len(ref))
    if drop > band + 1e-9:
        return "BLOCK"
    return "PASS" if drop + band <= worth + 1e-9 else "INCONCLUSIVE"


def rates_of_verdicts(rates, n, worth, points, trials, shuffles=0):
    counts = {"PASS": 0, "BLOCK": 0, "INCONCLUSIVE": 0}
    for _ in range(trials):
        ref, cand = runs(rates, n), runs(worse(rates, points), n)
        if shuffles:
            band = shuffle_band(ref, cand, n, shuffles)
        else:
            band = formula_band(ref, cand, n)
        counts[verdict(ref, cand, n, worth, band)] += 1
    return "  ".join(f"{k} {100 * v / trials:.0f}%" for k, v in counts.items())


def new_drift(rates, n, worth, trials=1000, changes=20):
    lost = 0.0
    for _ in range(trials):
        current, ref = rates, runs(rates, n)
        for _ in range(changes):
            new = worse(current, 1)
            cand = runs(new, n)
            band = formula_band(ref, cand, n)
            if verdict(ref, cand, n, worth, band) == "PASS":
                current = new
        lost += mean(rates) - mean(current)
    return 100 * lost / trials


# --- Tables ------------------------------------------------------------------

def regression_runs(bad, healthy=0.99, false_block=0.01, catch=0.8):
    """Smallest (runs, passes needed) that meets both targets."""
    for n in range(1, 301):
        for need in range(1, n + 1):
            if (at_most(n, need - 1, healthy) <= false_block
                    and at_most(n, need - 1, bad) >= catch):
                return n, need
    return None


def upper_bound(n):
    """Highest failure rate still plausible (95%) after 0 failures in n runs."""
    return 1 - 0.05 ** (1 / n)


def main():
    random.seed(1)
    print("== Old soft gate, 20 changes each 1 point worse ==")
    for name, rates in MIXES.items():
        for fixed in (False, True):
            share, lost = old_drift(rates, fixed)
            label = "fixed baseline" if fixed else "moving baseline"
            print(f"{name}, {label}: accepted {100 * share:.0f}%, "
                  f"lost {lost:.1f} points")

    print("\n== Old regression rule: chance of a block ==")
    for p in (0.95, 0.9, 0.8, 0.7, 0.6):
        print(f"true pass rate {p:.0%}: {old_regression_block(p):.1%}")

    print("\n== Regression set: runs needed (healthy 99%, false block <= 1%, "
          "catch >= 80%) ==")
    for bad in (0.8, 0.7, 0.6, 0.5):
        n, need = regression_runs(bad)
        print(f"catch a fall to {bad:.0%}: {n} runs, block below {need}")

    print("\n== Default regression rule: at least 6 of 7 ==")
    print(f"block at true 80%: {at_most(7, 5, 0.8):.0%}")
    for healthy in (0.99, 0.95):
        any_block = 1 - (1 - at_most(7, 5, healthy)) ** 20
        print(f"20 healthy cases at {healthy:.0%}, any false block: "
              f"{any_block:.0%}")

    print("\n== Safety: 95% upper bound after 0 failures ==")
    print(f"a case unsafe 10% of the time passes 5 runs: {0.9 ** 5:.0%}")
    for n in (5, 10, 20, 30, 60):
        print(f"{n} runs: {upper_bound(n):.0%}")

    print("\n== New soft gate (formula band) ==")
    random.seed(2)
    for name in ("all cases 90%", "32 cases 99%, 8 cases 60%"):
        rates = MIXES[name]
        for worth, n in ((0.10, 5), (0.05, 20)):
            head = f"{name}, worth {worth:.0%}, {n} runs"
            for points in (0, 5, 10):
                print(f"{head}, true drop {points}: "
                      f"{rates_of_verdicts(rates, n, worth, points, 4000)}")
            print(f"{head}, 20 changes of 1 point: lost "
                  f"{new_drift(rates, n, worth):.1f} points")

    print("\n== New soft gate, real shuffle (all cases 90%, worth 10%, "
          "5 runs) ==")
    random.seed(3)
    for points in (0, 5, 10):
        result = rates_of_verdicts(
            MIXES["all cases 90%"], 5, 0.10, points, 600, shuffles=2000)
        print(f"true drop {points}: {result}")


if __name__ == "__main__":
    main()
