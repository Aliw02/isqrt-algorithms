# Integer Square Root Algorithms — A Deep Dive

> **Reimplementing and studying CPython's `math.isqrt` algorithm in pure Python.**
> The goal was to understand how it works, not to outperform C.

## What Is This?

A hands-on exploration of integer square root algorithms for **arbitrarily large numbers** (thousands to tens of thousands of digits). We started from brute-force, worked through Newton's method, and ended up reimplementing CPython's own algorithm in pure Python.

## The Algorithms

### `sqrt_algos.py` — The Full Collection (10 algorithms)

| #  | Algorithm               | Approach                       | Complexity (practical)     |
|----|-------------------------|--------------------------------|----------------------------|
| 1  | Linear Search           | Brute force                    | O(√n) — unusable for big n |
| 2  | Bounded Binary Search   | Bit-length bounds + bisect     | O(log n)                   |
| 3  | Classic Newton          | Newton-Raphson, start from n   | O(log n · M(n))            |
| 4  | Hybrid Newton           | Bit-shift seed + Newton        | O(log n · M(n))            |
| 5  | Classic Div-Free        | Reciprocal Newton (no division)| O(log n · M(n))            |
| 6  | Hybrid Div-Free         | Bit-shift seed + Div-Free      | O(log n · M(n))            |
| 7  | CPython Standard        | CPython's bit-doubling method  | O(log n · M(n))            |
| 8  | CPython+Newton (Fixed)  | CPython seed + Newton polish   | O(log n · M(n))            |
| 9  | CPython+DivFree Hybrid  | CPython seed + Div-Free polish | O(log n · M(n))            |
| 10 | `math.isqrt`            | C built-in (reference)         | Fastest possible           |

### `cpython_netwon_fixed.py` — The Final Three

The focused comparison between:
- **CPython Standard** — faithful reimplementation of CPython's `math.isqrt` in pure Python
- **BEAST** — hybrid: Newton seed for top bits, then CPython's bit-doubling loop
- **Goldschmidt** — division-free iterative method (multiplication only)

All three include a **final correction step** to guarantee correctness:
```python
if (a + 1) * (a + 1) <= n: a += 1
elif a * a > n:            a -= 1
```

## Benchmark Results

**Machine:** Windows, Python 3.14, best of 50 runs per algorithm.

### Correctness
```
200,000 integers tested (0 to 199,999): 0 errors
Random large integers (50 to 50,000 bits): 0 errors
```

### Speed

| Algorithm     | 10^1000    | 10^10000   | 10^50000     |
|---------------|------------|------------|--------------|
| `math.isqrt`  | 0.0118 ms  | 0.5305 ms  | **6.1351 ms**|
| CPython-port  | 0.0303 ms  | 0.7799 ms  | 8.2069 ms    |
| BEAST         | 0.0345 ms  | 0.7792 ms  | 8.1046 ms    |
| Goldschmidt   | 0.6453 ms  | 23.7827 ms | 284.7614 ms  |

### Analysis

- **CPython-port and BEAST are nearly identical** in performance — within noise margin of each other.
- **Both are ~1.3x slower than `math.isqrt`** — because Python is interpreted, not because the algorithm is worse. The algorithm is literally the same one CPython uses internally.
- **Goldschmidt is 30-40x slower** — division-free methods trade division for many large multiplications, which is not a win in Python's BigInt arithmetic.
- **The final correction step** (`+1` / `-1` check) adds one or two multiplications — negligible overhead.

## The Honest Conclusion

We did **not** beat `math.isqrt`. That was never realistic — it runs the same algorithm in compiled C.

What we **did** accomplish:
- Understood exactly how CPython computes integer square roots for numbers with tens of thousands of digits
- Learned why the bit-doubling approach (building the answer one bit at a time from MSB to LSB) beats classic Newton for BigInt
- Learned why division-free (Goldschmidt) methods, despite being faster on hardware/FPUs, lose badly in software BigInt arithmetic
- Confirmed that the algorithm itself is near-optimal — the only way to go faster is to run it in a faster language

## Files

| File                        | Description                                         |
|-----------------------------|-----------------------------------------------------|
| `sqrt_algos.py`             | All 10 algorithms + correctness tests + benchmarks  |
| `cpython_netwon_fixed.py`   | Focused CPython vs BEAST vs Goldschmidt comparison   |
| `test_correctness_final.py` | Standalone 200,000-number correctness test           |

## Running

```bash
# Full algorithm suite (correctness + benchmark)
python sqrt_algos.py

# Focused CPython/BEAST/Goldschmidt (200k correctness + speed)
python cpython_netwon_fixed.py

# Standalone correctness test
python test_correctness_final.py
```

## Requirements

- Python 3.10+ (uses `sys.set_int_max_str_digits`)
- No external dependencies

## License

MIT
