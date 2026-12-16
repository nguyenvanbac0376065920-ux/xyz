import random
import time


def linear_search(arr, target):
    for i, x in enumerate(arr):
        if x == target:
            return i
    return -1


def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def avg_time_ms(func, arr, targets):
    start = time.perf_counter()
    for t in targets:
        func(arr, t)
    return (time.perf_counter() - start) / len(targets) * 1000


def run_benchmark(sizes=(1000, 5000, 10000, 20000, 50000, 100000), repeats=100):
    rows = []
    for n in sizes:
        arr = sorted(random.sample(range(n * 10), n))
        targets = random.sample(arr, repeats)

        # 確認兩種方法結果一致
        for t in targets:
            assert linear_search(arr, t) == binary_search(arr, t)

        lin = avg_time_ms(linear_search, arr, targets)
        bin_ = avg_time_ms(binary_search, arr, targets)
        rows.append({"資料筆數": n,
                     "線性搜尋 (ms)": lin,
                     "二元搜尋 (ms)": bin_,
                     "倍數": lin / bin_})
    return rows


if __name__ == "__main__":
    print("資料筆數 | 線性搜尋(ms) | 二元搜尋(ms) | 倍數")
    for r in run_benchmark():
        print(f"{r['資料筆數']:>8} | {r['線性搜尋 (ms)']:>12.4f} | "
              f"{r['二元搜尋 (ms)']:>12.5f} | {r['倍數']:>6.0f}x")
