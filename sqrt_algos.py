import timeit
import math
import time


# ============================================================
#  ALGORITHMS
# ============================================================

# 1. Linear Search (Brute Force)
def algo_1_linear_search(n):
    if n < 2: return n
    counter = 2
    while counter * counter <= n:
        if counter * counter == n: return counter
        counter += 1
    return counter - 1

# 2. Bounded Binary Search
def algo_2_bounded_binary(n):
    if n < 2: return n
    bit_length = n.bit_length()
    low = 1 << ((bit_length - 1) // 2)
    high = 1 << ((bit_length // 2) + 1)
    ans = low
    while low <= high:
        mid = (low + high) // 2
        sq = mid * mid
        if sq == n: return mid
        elif sq < n:
            ans = mid
            low = mid + 1
        else:
            high = mid - 1
    return ans

# 3. Standard Newton
def algo_3_standard_newton(n):
    if n < 2: return n
    x = n
    y = (x + 1) // 2
    while y < x:
        x = y
        y = (x + n // x) // 2
    return x

# 4. Hybrid Newton (Bit-shift seed)
def algo_4_hybrid_newton(n):
    if n < 2: return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x: return x
        x = y

# 5. Standard Div-Free Reciprocal Newton
def algo_5_standard_div_free(n):
    if n < 2: return n
    B = n.bit_length()
    S = B
    Y = 1 << (S - (B // 2) - 3)
    constant_3 = 3 << (2 * S)
    shift_amount = 2 * S + 1
    while True:
        Y_next = (Y * (constant_3 - n * Y * Y)) >> shift_amount
        if Y_next >= Y or Y_next <= 0: break
        Y = Y_next
    R = (n * Y) >> S
    if (R + 1) * (R + 1) <= n: return R + 1
    return R

# 6. Hybrid Div-Free (Bit-shift + Reciprocal Newton)
def algo_6_hybrid_div_free(n):
    if n < 2: return n
    B = n.bit_length()
    S = B
    Y = 1 << (S - (B // 2))
    constant_3 = 3 << (2 * S)
    shift_amount = 2 * S + 1
    for _ in range(15):
        Y_next = (Y * (constant_3 - n * Y * Y)) >> shift_amount
        if Y_next >= Y: break
        Y = Y_next
    R = (n * Y) >> S
    if (R + 1) * (R + 1) <= n: return R + 1
    return R

# 7. CPython Standard Equivalent
def algo_7_cpython_standard(n):
    if n < 0: raise ValueError("must be nonnegative")
    if n == 0: return 0
    c = (n.bit_length() - 1) // 2
    a = 1
    for s in reversed(range(c.bit_length())):
        d = c >> s
        e = c >> (s + 1)
        a = (a << (d - e - 1)) + (n >> (2 * c - e - d + 1)) // a
    return a



# 8. CPython + Newton Hybrid + fixed
# Helper function
def algo_8_cpython_standard(n):
    if n < 0: raise ValueError("must be nonnegative")
    if n == 0: return 0
    c = (n.bit_length() - 1) // 2
    a = 1
    for s in reversed(range(c.bit_length())):
        d = c >> s
        e = c >> (s + 1)
        a = (a << (d - e - 1)) + (n >> (2 * c - e - d + 1)) // a
    return a

# ALGO 8 fixed by add 1
def algo_8_cpython_newton_hybrid_fixed(n):
    if n < 2: return n
    B = n.bit_length()
    
    # If the number is small, let it be CPython
    if B <= 1024:
        return algo_8_cpython_standard(n)
        
    shift = B - 1024
    if shift % 2 != 0: shift += 1
    
    top_n = n >> shift
    seed = algo_7_cpython_standard(top_n)
    
    # التعديل الحاسم: إضافة +1 لضمان أن التخمين (Overestimate)
    # ثم إزاحته لموقعه الصحيح
    x = (seed + 1) << (shift // 2)
    
    while True:
        y = (x + n // x) // 2
        if y >= x: 
            return x
        x = y


# 9. CPython + Div-Free Hybrid
def algo_9_cpython_divfree_hybrid(n):
    if n < 2: return n
    B = n.bit_length()
    if B <= 1024:
        return algo_7_cpython_standard(n)
    shift = B - 1024
    if shift % 2 != 0: shift += 1
    top_n = n >> shift
    root_top = algo_7_cpython_standard(top_n)
    S = B
    Y = (1 << S) // (root_top << (shift // 2))
    constant_3 = 3 << (2 * S)
    shift_amount = 2 * S + 1
    for _ in range(15):
        Y_next = (Y * (constant_3 - n * Y * Y)) >> shift_amount
        if Y_next >= Y: break
        Y = Y_next
    R = (n * Y) >> S
    if (R + 1) * (R + 1) <= n: return R + 1
    return R

# 10. math.isqrt (C built-in)
def algo_10_math_isqrt(n):
    return math.isqrt(n)


# ============================================================
#  CORRECTNESS CHECK
# ============================================================

ALGORITHMS = {
    "01. Linear Search    ": algo_1_linear_search,
    "02. Bounded Binary   ": algo_2_bounded_binary,
    "03. Classic Newton   ": algo_3_standard_newton,
    "04. Hybrid Newton    ": algo_4_hybrid_newton,
    "05. Classic Div-Free ": algo_5_standard_div_free,
    "06. Hybrid Div-Free  ": algo_6_hybrid_div_free,
    "07. CPython Standard ": algo_7_cpython_standard,
    "08. CPython+Newton+Fixed  ": algo_8_cpython_newton_hybrid_fixed,
    "09. CPython+DivFree  ": algo_9_cpython_divfree_hybrid,
    # "10. CPython+Newton+Fixed   ": algo_8_cpython_newton_hybrid_fixed,
}

SLOW_ALGOS = {"01. Linear Search    ", "03. Classic Newton   ", "05. Classic Div-Free "}

def verify_correctness():
    print("=" * 65)
    print("   CORRECTNESS VERIFICATION")
    print("=" * 65)

    test_cases = [
        ("Zero",            0),
        ("One",             1),
        ("Perfect sq",      9),
        ("Non-perfect sq",  10),
        ("Large perfect",   (10**6)**2),
        ("Large non-perf",  10**13 + 7),
        ("Medium",          10**10),
        ("Massive",         10**1000),
        ("Huge",            10**10000),
    ]

    all_passed = True
    for label, n in test_cases:
        expected = math.isqrt(n)
        skip_slow = (n > 10**12)
        print(f"\n  n = {label}")
        for name, func in ALGORITHMS.items():
            if skip_slow and name in SLOW_ALGOS:
                print(f"    {name}: SKIPPED (too slow)")
                continue
            try:
                result = func(n)
                status = "✓" if result == expected else f"✗ got {result}, expected {expected}"
                if result != expected:
                    all_passed = False
            except Exception as ex:
                status = f"ERROR: {ex}"
                all_passed = False
            print(f"    {name}: {status}")

    print()
    if all_passed:
        print("  ✅ ALL PASSED — Benchmarking is meaningful.\n")
    else:
        print("  ❌ SOME FAILED — Do NOT trust benchmark results.\n")
    return all_passed


# ============================================================
#  BENCHMARK
# ============================================================

def bench(func, n, repeat):
    """Return average time per call in seconds."""
    t = timeit.timeit(lambda: func(n), number=repeat)
    return t / repeat


def run_benchmark():
    print("=" * 65)
    print("   BENCHMARK  (averaged, not single-shot)")
    print("=" * 65)

    test_cases = [
        ("Medium   (10^10)",    10**10,    5000),
        ("Massive  (10^1000)",  10**1000,  200),
        ("Huge     (10^10000)", 10**10000, 20),
    ]

    for label, n, repeat in test_cases:
        print(f"\n--- {label}  (repeat={repeat}) ---")

        results = []
        for name, func in ALGORITHMS.items():
            if n > 10**12 and name in SLOW_ALGOS:
                continue
            if n > 10**10 and name in {"1. Linear Search    ", "2. Bounded Binary   ",
                                        "3. Classic Newton   ", "5. Classic Div-Free "}:
                if n >= 10**1000:
                    continue

            avg = bench(func, n, repeat)
            results.append((name, avg))

        # Add math.isqrt separately (always)
        avg_c = bench(algo_10_math_isqrt, n, repeat)
        results.append(("10. math.isqrt (C)  ", avg_c))

        # Sort by speed
        results.sort(key=lambda x: x[1])

        baseline = results[0][1]
        for name, avg in results:
            bar_len = int((avg / baseline) * 30)
            bar = "█" * min(bar_len, 60)
            print(f"  {name}: {avg*1e6:>10.2f} µs  {bar}")

        print(f"\n  🏆 Fastest: {results[0][0].strip()}")
        if len(results) > 1:
            ratio = results[-1][1] / results[0][1]
            print(f"  📉 Slowest is {ratio:.1f}x slower than fastest")
        print("\n" + "-" * 65)

# ==========================================
# بيئة الاختبار والدقة (Correctness & Speed)
# ==========================================
def test_algo_8_fixed():
    print("=" * 60)
    print("   ALGO 8 (FIXED) - CORRECTNESS & SPEED TEST")
    print("=" * 60)
    
    test_cases = [
        ("Medium (10^10)", 10**10),
        ("Large Perfect ((10^6)^2)", (10**6)**2),
        ("Large Non-Perfect", 10**13 + 7),
        ("Massive (10^1000)", 10**1000),
        ("Huge Edge Case (10^10000)", 10**10000)
    ]
    
    all_passed = True
    for label, n in test_cases:
        expected = math.isqrt(n)
        
        start = time.perf_counter()
        result = algo_8_cpython_newton_hybrid_fixed(n)
        elapsed = time.perf_counter() - start
        
        if result == expected:
            print(f"[✓ PASSED] {label:<26}: {elapsed:.6f} seconds")
        else:
            print(f"[✗ FAILED] {label:<26}")
            print(f"   -> Expected ends with: ...{str(expected)[-15:]}")
            print(f"   -> Result ends with  : ...{str(result)[-15:]}")
            all_passed = False
            
    print("-" * 60)
    if all_passed:
        print("🏆 النتيجة النهائية: دقة 100% في جميع الاختبارات.")
        print("تم إصلاح الثغرة الرياضية بنجاح دون التضحية بالسرعة.")
    else:
        print("❌ لا تزال هناك مشاكل في الدقة.")


# ============================================================
#  MAIN
# ============================================================

if __name__ == "__main__":
    passed = verify_correctness()
    if passed:
        run_benchmark()
        # print("\n" + "=" * 65)
        # print("   ANALYSIS")
        # print("=" * 65)
        # print("\n  1. CPython Standard (7)")
        # print("     - Uses bit-shift seed + Newton.")
        # print("     - Very fast for small numbers.")
        # print("     - Slows down for huge numbers (10^1000+) due to bit-shift overhead.")
        
        # print("\n  2. CPython+Newton+Fixed (10)")
        # print("     - Hybrid: CPython for seed, Newton for refinement.")
        # print("     - The '+1' fix makes it robust.")
        # print("     - Should be very close to CPython Standard, maybe slightly faster for huge numbers.")
        
        # print("\n  3. CPython+DivFree (9)")
        # print("     - Hybrid: CPython for seed, Div-Free Newton for refinement.")
        # print("     - Div-Free avoids expensive division operations.")
        # print("     - Should be faster than Standard for very large numbers.")
        
        # print("\n  4. math.isqrt (C)")
        # print("     - Implemented in C, highly optimized.")
        # print("     - Should be the fastest overall.")
        
        # print("\n  5. Hybrid Div-Free (6)")
        # print("     - Pure Python implementation of Div-Free Newton.")
        # print("     - Should be slower than CPython versions due to Python overhead.")
        
        # print("\n  6. Bounded Binary (2)")
        # print("     - Logarithmic time complexity.")
        # print("     - Slower than Newton methods for large numbers.")
        
        # print("\n  7. Linear Search (1)")
        # print("     - Brute force.")
        # print("     - Extremely slow for large numbers.")
        
        # print("\n  8. Classic Newton (3)")
        # print("     - Pure Newton without bit-shift optimization.")
        # print("     - Slower than Hybrid Newton.")
        
        # print("\n  9. Classic Div-Free (5)")
        # print("     - Pure Div-Free Newton without bit-shift optimization.")
        # print("     - Slower than Hybrid Div-Free.")
        
        # print("\n  EXPECTED SPEED ORDER (fastest to slowest):")
        # print("  1. math.isqrt (C)")
        # print("  2. CPython+Newton+Fixed (10)")
        # print("  3. CPython+Newton (8)")
        # print("  4. CPython+DivFree (9)")
        # print("  5. Hybrid Div-Free (6)")
        # print("  6. Bounded Binary (2)")
        # print("  7. Classic Newton (3)")
        # print("  8. Classic Div-Free (5)")
        # print("  9. Linear Search (1)")
        
        # print("\n  NOTE: For very small numbers (< 1000), the overhead of Newton methods might make them slower than Binary Search.")
        test_algo_8_fixed()
    else:
        print("Fix correctness issues before benchmarking.")

    test_algo_8_fixed()