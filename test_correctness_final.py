import math
import sys
import time
import random
import collections

sys.set_int_max_str_digits(2_000_000)

from cpython_netwon_fixed import algo_cpython_standard, algo_final_boss_beast


# اختبار 1: كل الأرقام من 0 إلى 199999 (شامل، بدون انتقاء)
diffs_cpython = collections.Counter()
diffs_beast = collections.Counter()

for n in range(0, 200_000):
    expected = math.isqrt(n)
    r1 = algo_cpython_standard(n)
    r2 = algo_final_boss_beast(n)
    diffs_cpython[r1 - expected] += 1
    diffs_beast[r2 - expected] += 1

total = 200_000
wrong_cpython = total - diffs_cpython[0]
wrong_beast = total - diffs_beast[0]
print(f"CPython-port -> أخطاء: {wrong_cpython} ({wrong_cpython/total*100:.2f}%) | {dict(diffs_cpython)}")
print(f"BEAST        -> أخطاء: {wrong_beast} ({wrong_beast/total*100:.2f}%) | {dict(diffs_beast)}")

# اختبار 2: أرقام عشوائية ضخمة (غير تربيع تام)
random.seed(42)
for bits in [50, 200, 1000, 5000, 20000, 50000]:
    n = random.getrandbits(bits) | 1
    expected = math.isqrt(n)
    r1 = algo_cpython_standard(n)
    r2 = algo_final_boss_beast(n)
    print(bits, "OK" if r1==expected else f"WRONG +{r1-expected}",
                "OK" if r2==expected else f"WRONG +{r2-expected}")

# اختبار 3: 10 أرقام (2 صغار/3 متوسطة/5 كبيرة) - دقة وسرعة
test_numbers = {
    "صغير 1": 9973*9974, "صغير 2": 99991*99992,
    "متوسط 1": 10**12+999, "متوسط 2": 10**20+12345, "متوسط 3": 10**40+7,
    "كبير 1": 10**100+1, "كبير 2": 10**500+3, "كبير 3": 10**1000+1,
    "كبير 4": 10**10000+1, "كبير 5": 10**50000+1,
}
for label, n in test_numbers.items():
    expected = math.isqrt(n)
    reps = 50 if n.bit_length() > 1000 else 2000
    t0=time.perf_counter()
    for _ in range(reps): r1 = algo_cpython_standard(n)
    t1 = (time.perf_counter()-t0)/reps*1e6
    t0=time.perf_counter()
    for _ in range(reps): r2 = algo_final_boss_beast(n)
    t2 = (time.perf_counter()-t0)/reps*1e6
    print(label, r1==expected, r2==expected, f"{t1:.2f}us", f"{t2:.2f}us")
