"""Reproduce the simulated and computed figures of step 6, the gate.

Run:  python3 scripts/gate_numbers.py     (standard library only, a few minutes)

Assumptions:
- Runs are independent, and each case has a fixed true pass rate.
- A change that is "1 point worse" lowers every case's pass rate by 0.01.
- The new soft gate includes the floor (80%) unless a line says otherwise.
- Simulated figures use a fixed seed. They move slightly with another seed.
- "Real shuffle" is the rule in the guide. "Formula band" is a faster
  approximation of it, used for the run table and the long series of changes.
"""

import random
from bisect import bisect_left
from concurrent.futures import ProcessPoolExecutor
from math import comb, sqrt

CASES = 40
FLOOR = 0.80  # the Docs Helper floor; 0 switches the rule off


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


# --- The old soft gate -------------------------------------------------------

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


def verdict(ref, cand, n, worth, band, floor=FLOOR):
    if sum(cand) / (n * len(cand)) < floor - 1e-9:
        return "BLOCK"
    drop = (sum(ref) - sum(cand)) / (n * len(ref))
    if drop > band + 1e-9:
        return "BLOCK"
    return "PASS" if drop + band <= worth + 1e-9 else "INCONCLUSIVE"


def count_verdicts(rates, n, worth, points, trials, shuffles=0,
                   floor=FLOOR):
    counts = {"PASS": 0, "BLOCK": 0, "INCONCLUSIVE": 0}
    for _ in range(trials):
        ref, cand = runs(rates, n), runs(worse(rates, points), n)
        if shuffles:
            band = shuffle_band(ref, cand, n, shuffles)
        else:
            band = formula_band(ref, cand, n)
        counts[verdict(ref, cand, n, worth, band, floor)] += 1
    return counts


def percentages(counts):
    total = sum(counts.values())
    return "  ".join(f"{k} {100 * v / total:.0f}%" for k, v in counts.items())


def rates_of_verdicts(rates, n, worth, points, trials, floor=FLOOR):
    """Verdict shares with the formula band."""
    return percentages(count_verdicts(rates, n, worth, points, trials,
                                      floor=floor))


# Soft gate odds quoted in the guide: cases, pass rate, floor, true drop.
SHUFFLED = [
    (40, 0.9, 0.80, 0), (40, 0.9, 0.80, 5), (40, 0.9, 0.80, 10),
    (40, 0.9, 0.85, 5),
    (24, 0.9, 0.80, 0), (24, 0.9, 0.80, 10),
    (10, 0.9, 0.80, 0), (10, 0.9, 0.80, 10),
    (40, 0.8, 0.80, 0),
]
PARTS = 8  # each setting is split in parts, so that they can run in parallel


def shuffled_part(job):
    """250 trials of one setting with the real rule (worth 10%, 5 runs)."""
    seed, (cases, rate, floor, points) = job
    random.seed(seed)
    return count_verdicts([rate] * cases, 5, 0.10, points, 250,
                          shuffles=1000, floor=floor)


def new_drift(rates, n, worth, trials=1000, changes=20, floor=FLOOR):
    """Mean points lost, and share of series that lose more than 10 points."""
    lost, over = 0.0, 0
    for _ in range(trials):
        current, ref = rates, runs(rates, n)
        for _ in range(changes):
            new = worse(current, 1)
            cand = runs(new, n)
            band = formula_band(ref, cand, n)
            if verdict(ref, cand, n, worth, band, floor) == "PASS":
                current = new
        loss = mean(rates) - mean(current)
        lost += loss
        over += loss > 0.10 + 1e-9
    return 100 * lost / trials, over / trials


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
    with ProcessPoolExecutor(max_workers=4) as pool:
        # The slow simulations run in the background while the rest prints.
        shuffled = [pool.submit(shuffled_part, (100 * i + part, setting))
                    for i, setting in enumerate(SHUFFLED)
                    for part in range(PARTS)]
        report(shuffled)


def report(shuffled):
    random.seed(1)
    print("== Old soft gate, 20 changes each 1 point worse ==")
    for name, rates in MIXES.items():
        for fixed in (False, True):
            share, lost = old_drift(rates, fixed)
            label = "fixed baseline" if fixed else "moving baseline"
            print(f"{name}, {label}: accepted {100 * share:.0f}%, "
                  f"lost {lost:.1f} points")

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
            lost, over = new_drift(rates, n, worth)
            print(f"{head}, 20 changes of 1 point: lost {lost:.1f} points, "
                  f"over 10 points in {over:.1%} of series")

    print("\n== New soft gate, real shuffle (worth 10%, 5 runs) ==")
    for i, (cases, rate, floor, points) in enumerate(SHUFFLED):
        total = {}
        for part in shuffled[i * PARTS:(i + 1) * PARTS]:
            for name, count in part.result().items():
                total[name] = total.get(name, 0) + count
        print(f"{cases} cases at {rate:.0%}, floor {floor:.0%}, "
              f"true drop {points}: {percentages(total)}")

    print("\n== Gate tests at other pass rates (formula band, 40 cases, "
          "worth 10%, 5 runs) ==")
    random.seed(6)
    for p in (0.9, 0.8):
        for floor in (0.0, FLOOR):
            rates = [p] * CASES
            head = f"all cases {p:.0%}, floor {floor:.0%}"
            for points in (0, 10):
                result = rates_of_verdicts(rates, 5, 0.10, points, 4000,
                                           floor=floor)
                print(f"{head}, true drop {points}: {result}")
            lost, over = new_drift(rates, 5, 0.10, floor=floor)
            print(f"{head}, series: lost {lost:.1f} points, "
                  f"over 10 points in {over:.1%} of series")

    print("\n== Run table (formula band): 20 point drop, 5 runs "
          "(all cases 90%) ==")
    random.seed(7)
    for floor in (0.0, FLOOR):
        for points in (0, 20):
            result = rates_of_verdicts(MIXES["all cases 90%"], 5, 0.20,
                                       points, 4000, floor=floor)
            print(f"floor {floor:.0%}, true drop {points}: {result}")
    for n in (5, 20):
        print(f"model calls, {CASES} cases x {n} runs: {CASES * n}")

    print("\n== Three soft criteria, each blocking 5% by chance ==")
    print(f"at least one blocks (if independent): {1 - 0.95 ** 3:.0%}")


if __name__ == "__main__":
    main()
