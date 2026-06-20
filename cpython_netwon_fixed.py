import time
import math
import sys
import json
import random

# Enable handling massive integers
sys.set_int_max_str_digits(1000000)
sys.stdout.reconfigure(encoding='utf-8')

try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

# ============================================================
#  THE CHAMPIONS LEAGUE
# ============================================================

def algo_cpython_standard(n):
    """Reimplementation of CPython algorithm in Python, with final correction step."""
    if n < 0: raise ValueError("must be nonnegative")
    if n == 0: return 0
    c = (n.bit_length() - 1) // 2
    a = 1
    for s in reversed(range(c.bit_length())):
        d = c >> s
        e = c >> (s + 1)
        a = (a << (d - e - 1)) + (n >> (2 * c - e - d + 1)) // a
    # Final correction step: ensure accuracy
    if (a + 1) * (a + 1) <= n: a += 1
    elif a * a > n:            a -= 1
    return a

def algo_final_boss_beast(n):
    """Same idea as CPython with Newton's seed for higher bits + final correction."""
    if n < 4: return 1 if n > 0 else 0
    c = (n.bit_length() - 1) // 2
    s_start = c.bit_length() - 6
    if s_start < 0: s_start = 0
    e = c >> s_start
    top_n = n >> (2 * c - 2 * e)
    a = 1 << ((top_n.bit_length() + 1) // 2)
    for _ in range(6): a = (a + top_n // a) // 2
    for s in reversed(range(s_start)):
        d = c >> s
        prev_e = c >> (s + 1)
        a = (a << (d - prev_e - 1)) + (n >> (2 * c - prev_e - d + 1)) // a
    # Final correction step: ensure accuracy
    if (a + 1) * (a + 1) <= n: a += 1
    elif a * a > n:            a -= 1
    return a

def algo_goldschmidt_pure(n):
    """
    GOLDSCHMIDT: Multi-threaded logic emulation.
    Uses a small seed and converges via independent multiplications.
    """
    if n < 2: return n
    b_len = n.bit_length()
    S = b_len + 64 # Guard bits
    
    # 1. Seed from top 64 bits
    shift = max(0, b_len - 64)
    if shift % 2 != 0: shift += 1
    top_n = n >> shift
    seed_root = math.isqrt(top_n)
    
    # x is the root estimate, scaled
    x = seed_root << (shift // 2)
    x_s = x << S
    
    # h is approx 1/(2*x), scaled
    # We need a precise start for h
    h = (1 << (2 * S)) // (2 * x_s if x_s != 0 else 1)
    
    # 2. Iterate (Multiplication only)
    # Target value is sqrt(n)
    # We need to include n in the convergence
    # Goldschmidt: x_{n+1} = x_n * (1 + r), g_{n+1} = g_n * (1 + 2r) ... no.
    # Standard: r = 0.5 - (n * h * h)
    # x = n * h
    
    # Let's use the simpler version:
    # x converges to 1/sqrt(n)
    # Then sqrt(n) = n * x
    
    y = h << 1 # y is approx 1/sqrt(n)
    half = 1 << (S - 1)
    n_s = n << S
    
    for _ in range(12):
        # r = 1.5 - 0.5 * n * y^2
        # r_s = (3/2 * 2^S) - (n * y^2 / 2)
        # We'll use y_next = y * (3 - n*y^2) / 2
        y = (y * ((3 << (2 * S)) - (n * y * y))) >> (2 * S + 1)
        if y <= 0: break
    
    res = (n * y) >> S
    # Final Floor
    if (res + 1)**2 <= n: res += 1
    elif res**2 > n: res -= 1
    elif res**2 > n: res -= 1 
        
    return res

ALGORITHMS = {
    "01. CPython Standard": algo_cpython_standard,
    "02. Final Boss (BEAST)": algo_final_boss_beast,
    "03. Goldschmidt (PARA)": algo_goldschmidt_pure,
}

# ============================================================
#  اختبار الدقة على 200,000 رقم عشوائي
# ============================================================

def run_correctness_200k():
    print("=" * 80)
    print("   CORRECTNESS TEST — 200,000 RANDOM NUMBERS")
    print("   (The reference: math.isqrt — built in C)")
    print("=" * 80)

    ranges = [
        ("Small   [0, 10^6]",       0,          10**6,     40_000),
        ("Medium  [10^6, 10^12]",   10**6,      10**12,    40_000),
        ("Large   [10^12, 10^18]",  10**12,     10**18,    40_000),
        ("Huge    [10^18, 10^100]", 10**18,     10**100,   40_000),
        ("Massive [10^100, 10^200]",10**100,    10**200,   40_000),
    ]

    total_errors = {name: 0 for name in ALGORITHMS}
    total_tested = 0

    for label, lo, hi, count in ranges:
        print(f"\n  [{label}]  ({count:,} numbers)")
        samples = [random.randint(lo, hi) for _ in range(count)]
        total_tested += count
        errors_in_range = {name: 0 for name in ALGORITHMS}

        for n in samples:
            expected = math.isqrt(n)
            for name, func in ALGORITHMS.items():
                result = func(n)
                if result != expected:
                    errors_in_range[name] += 1
                    total_errors[name] += 1

        for name in ALGORITHMS:
            e = errors_in_range[name]
            status = "[OK] PERFECT" if e == 0 else f"[FAIL] {e} ERRORS"
            print(f"    {name:<30}: {status}")

    print()
    print("  " + "-" * 60)
    print(f"  GRAND TOTAL  ({total_tested:,} numbers tested):")
    all_perfect = True
    for name in ALGORITHMS:
        e = total_errors[name]
        status = "[OK]  0 errors" if e == 0 else f"[FAIL]  {e} errors"
        print(f"    {name:<30}: {status}")
        if e != 0:
            all_perfect = False
    print()
    if all_perfect:
        print("  [PASS] The result: 100% accuracy in all algorithms on 200,000 numbers.")
    else:
        print("  [FAIL] There are errors -- do not trust the speed results.")
    print("=" * 80)
    return all_perfect


# ============================================================
#  قياس السرعة (بعد التصحيح) — مع وصف صريح
# ============================================================

def run_performance_suite():
    ITERATIONS = 50
    print("=" * 80)
    print("   SPEED BENCHMARK — After adding the final correction step")
    print("   (Reimplementing the CPython algorithm in Python, with improvement attempts.")
    print("    The expected result: we did not outperform CPython — but this is what we learned.)")
    print("=" * 80)

    test_cases = [
        ("Massive (10^1000)",   10**1000,   ITERATIONS),
        ("Huge    (10^10000)",  10**10000,  ITERATIONS),
        ("Galactic(10^50000)",  10**50000,  ITERATIONS),
    ]

    results = {label: {} for label, *_ in test_cases}

    header = f"{'Algorithm':<30}"
    for label, *_ in test_cases:
        header += f"  {label:<20}"
    print(header)
    print("─" * 100)

    # أضف math.isqrt كمرجع
    all_algos = dict(ALGORITHMS)
    all_algos["  math.isqrt (C-builtin)"] = math.isqrt

    for name, func in all_algos.items():
        row = f"{name:<30}"
        for label, n, reps in test_cases:
            try:
                times = []
                for _ in range(reps):
                    t0 = time.perf_counter()
                    _ = func(n)
                    times.append(time.perf_counter() - t0)
                best = min(times)
                results[label][name] = best
                row += f"  {best*1000:<20.4f}"
            except Exception as ex:
                row += f"  {'ERROR':<20}"
        print(row)

    print("─" * 100)
    print("  (The numbers are in milliseconds — the lower the faster)")
    print()

    # تحليل صريح
    print("  📊 The honest conclusion:")
    print("  ─────────────────────────────────────────────────────")
    for label, n, _ in test_cases:
        c_time = results[label].get("  math.isqrt (C-builtin)", None)
        print(f"  [{label}]")
        for name, t in sorted(results[label].items(), key=lambda x: x[1]):
            if c_time and c_time > 0:
                ratio = t / c_time
                note = f"({ratio:.2f}x مقارنة بـ C)"
            else:
                note = ""
            print(f"    {name:<30}: {t*1000:.4f} ms  {note}")
        print()

    print("  💡 The lesson learned:")
    print("  - The algorithms are implemented in Python — not C.")
    print("  - Adding a correction step (if/elif) adds one or two multiplications — no noticeable effect.")
    print("  - math.isqrt (C) is faster because it is compiled, not because its algorithm is better.")
    print("  - The real goal of this file is to understand how the algorithm works, not to outperform C.")
    print("=" * 80)


if __name__ == "__main__":
    ok = run_correctness_200k()
    if ok:
        run_performance_suite()
    else:
        print("\n⚠️  Fix errors first before measuring speed.")