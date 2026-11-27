#!/usr/bin/env python3
"""
verify_goldbach.py

Finite computational check of the least-prime-summand statistic for
Goldbach representations.

For every even integer n, define

    p_min(n) = min { p : p is prime and n - p is prime }

and test two inequalities for every even n in [6, 4_000_000]:

    Claim A:  p_min(n) <= (ln n)^2
    Claim B:  p_min(n) <= 3.3 * (ln n)^2

IMPORTANT: this is a finite numerical experiment. It is NOT a proof of
Goldbach's conjecture and does not establish either inequality for all
even n. Results are preliminary until independently reproduced.

Uses only the Python standard library.
"""

import math
import sys
import time
from itertools import compress

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
START = 6                  # first even n tested (task specification)
LIMIT = 4_000_000          # last n tested, inclusive
CLAIM_A_CONST = 1.0        # Claim A: p_min <= 1.0 * (ln n)^2
CLAIM_B_CONST = 3.3        # Claim B: p_min <= 3.3 * (ln n)^2

# Candidate records supplied by the user, to be checked against the
# computed values. They are NOT used to decide the result.
CANDIDATES = {
    194470: 383,
    413572: 389,
    503222: 523,
    1077422: 601,
    3526958: 727,
    3807404: 751,
}


# ---------------------------------------------------------------------------
# Sieve of Eratosthenes
# ---------------------------------------------------------------------------
def sieve(limit):
    """Return a bytearray s where s[k] == 1 iff k is prime, for 0 <= k <= limit."""
    s = bytearray([1]) * (limit + 1)
    s[0] = 0
    if limit >= 1:
        s[1] = 0
    for i in range(2, int(limit ** 0.5) + 1):
        if s[i]:
            # Zero out multiples of i starting at i*i.
            s[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return s


# ---------------------------------------------------------------------------
# Least prime summand
# ---------------------------------------------------------------------------
def p_min(n, is_prime, primes):
    """
    Smallest prime p with n - p also prime.

    Because p and n - p play symmetric roles, the smallest valid p is always
    at most n/2. So the search only needs primes up to n // 2.
    Returns None if no representation is found (which would contradict
    Goldbach for this n and must be reported, not hidden).
    """
    half = n // 2
    for p in primes:
        if p > half:
            return None
        if is_prime[n - p]:
            return p
    return None


# ---------------------------------------------------------------------------
# Main verification
# ---------------------------------------------------------------------------
def main():
    t_start = time.perf_counter()

    print("verify_goldbach.py")
    print(f"Range of even n: {START} to {LIMIT} inclusive")
    print(f"Claim A: p_min(n) <= 1.0 * (ln n)^2")
    print(f"Claim B: p_min(n) <= {CLAIM_B_CONST} * (ln n)^2")
    print("This is a finite numerical check, NOT a proof of Goldbach's conjecture.")
    print()

    if LIMIT < START:
        print("ERROR: LIMIT must be at least START.", file=sys.stderr)
        sys.exit(1)

    # Sieve once up to LIMIT (every n - p with p <= n/2 is at most LIMIT).
    is_prime = sieve(LIMIT)
    primes = list(compress(range(LIMIT + 1), is_prime))
    print(f"Primes up to {LIMIT}: {len(primes)}")
    print()

    checked = 0
    violations_a = 0
    violations_b = 0
    no_representation = []     # any even n where no pair was found
    records = []               # (n, p_min) at each new record high
    best_p = 0
    max_ratio = 0.0
    max_ratio_n = None
    max_ratio_p = None
    candidate_values = {}      # n -> computed p_min for candidate n

    for n in range(START, LIMIT + 1, 2):
        checked += 1
        p = p_min(n, is_prime, primes)

        if p is None:
            no_representation.append(n)
            continue

        ln_sq = math.log(n) ** 2

        if p > CLAIM_A_CONST * ln_sq:
            violations_a += 1
        if p > CLAIM_B_CONST * ln_sq:
            violations_b += 1

        ratio = p / ln_sq
        if ratio > max_ratio:
            max_ratio = ratio
            max_ratio_n = n
            max_ratio_p = p

        if p > best_p:
            best_p = p
            records.append((n, p))

        if n in CANDIDATES:
            candidate_values[n] = p

    elapsed = time.perf_counter() - t_start

    # ---- Output ----------------------------------------------------------
    print("RESULTS")
    print("-" * 60)
    print(f"1. Even integers checked: {checked}")
    print(f"2. Claim A violations (p_min > (ln n)^2): {violations_a}")
    print(f"3. Claim B violations (p_min > 3.3 (ln n)^2): {violations_b}")
    print(f"   Even n with no representation found: {len(no_representation)}")
    if no_representation:
        print(f"   First few: {no_representation[:10]}")
    print()

    print("4. New record highs of p_min(n) (n, p_min):")
    for n, p in records:
        print(f"   n = {n:>9}   p_min = {p}")
    print()

    print("5. Maximum ratio p_min(n) / (ln n)^2:")
    if max_ratio_n is not None:
        print(f"   ratio = {max_ratio:.4f} at n = {max_ratio_n}, p_min = {max_ratio_p}")
    else:
        print("   not available (no representations found)")
    print()

    print("6. Candidate record check:")
    all_match = True
    for n, reported in sorted(CANDIDATES.items()):
        computed = candidate_values.get(n)
        if computed is None:
            status = "NOT COMPUTED"
            all_match = False
        elif computed == reported:
            status = "MATCH"
        else:
            status = "MISMATCH"
            all_match = False
        shown = "n/a" if computed is None else str(computed)
        print(f"   n = {n:>9}  reported p = {reported:>4}  computed p = {shown:>4}  {status}")
    print(f"   All candidates match: {all_match}")
    print()

    print(f"7. Total execution time: {elapsed:.2f} seconds")
    print()
    print("Reminder: finite computation only. Results are preliminary until")
    print("independently reproduced. This does not prove Goldbach's conjecture")
    print("or either inequality for all even n.")


if __name__ == "__main__":
    main()
