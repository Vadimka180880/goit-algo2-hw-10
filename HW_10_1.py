# main.py
import random
import time
import argparse
from typing import List, Tuple, Callable, Dict
import matplotlib.pyplot as plt

# Hoare partition (in-place) за фіксованим pivot_value

def _hoare_partition(a: List[int], lo: int, hi: int, pivot_value: int) -> int:
    i, j = lo - 1, hi + 1
    while True:
        i += 1 
        while a[i] < pivot_value:
            i += 1
        j -= 1
        while a[j] > pivot_value:
            j -= 1
        if i >= j:
            return j
        a[i], a[j] = a[j], a[i]

# Узагальнений ітеративний QuickSort (тільки вибір pivot різний)

def _iterative_quicksort(a: List[int], pick_pivot: Callable[[int, int], int]) -> None:
    if len(a) < 2:
        return  
    stack: List[Tuple[int, int]] = [(0, len(a) - 1)]
    while stack:    
        lo, hi = stack.pop()    
        while lo < hi:
            p_idx = pick_pivot(lo, hi) 
            pv = a[p_idx]
            p = _hoare_partition(a, lo, hi, pv)

            # Хвостова рекурсія: спершу менший підмасив, більший у стек
            left_lo, left_hi = lo, p
            right_lo, right_hi = p + 1, hi
            if (left_hi - left_lo) < (right_hi - right_lo):
                if right_lo < right_hi:
                    stack.append((right_lo, right_hi))
                hi = left_hi
            else:
                if left_lo < left_hi:
                    stack.append((left_lo, left_hi))
                lo = right_lo

# Публічні сортери

def randomized_quick_sort(arr: List[int]) -> List[int]:
    """Рандомізований QuickSort: pivot = random [lo, hi] на кожній партиції."""
    a = arr.copy()
    _iterative_quicksort(a, lambda lo, hi: random.randint(lo, hi)) 
    return a

def deterministic_quick_sort(arr: List[int], rule: str = "middle") -> List[int]:    
    """
    Детермінований QuickSort з фіксованим вибором pivot:
    rule: 'first' | 'last' | 'middle' | 'median3'
    """
    if rule not in {"first", "last", "middle", "median3"}:
        raise ValueError("rule must be 'first', 'last', 'middle', or 'median3'")

    a = arr.copy()
    if rule == "first":
        picker = lambda lo, hi: lo
    elif rule == "last":
        picker = lambda lo, hi: hi
    elif rule == "middle":
        picker = lambda lo, hi: lo + (hi - lo) // 2
    else:  
        def picker(lo: int, hi: int, arr=a) -> int:
            mid = lo + (hi - lo) // 2
            lo_v, mid_v, hi_v = arr[lo], arr[mid], arr[hi]
            if lo_v > mid_v:
                lo, mid = mid, lo
                lo_v, mid_v = mid_v, lo_v
            if mid_v > hi_v:
                mid, hi = hi, mid
                mid_v, hi_v = hi_v, mid_v
            if lo_v > mid_v:
                lo, mid = mid, lo
            return mid

    _iterative_quicksort(a, picker)
    return a

def randomized_quick_sort_shuffle(arr: List[int], det_rule: str = "middle") -> List[int]:
    """
    «Рандомізація один раз»: перемішуємо масив, далі детерміновано (часто швидше у Python).
    det_rule: 'middle' або 'median3' рекомендовано.
    """
    a = arr.copy()  
    random.shuffle(a)
    return deterministic_quick_sort(a, det_rule)

# Генерація тестових масивів

def generate_array(n: int, kind: str, rnd: random.Random) -> List[int]:
    if kind == "random":
        return [rnd.randint(-1_000_000, 1_000_000) for _ in range(n)]
    elif kind == "sorted": 
        return list(range(n))
    elif kind == "reversed":
        return list(range(n, 0, -1))
    elif kind == "constant":
        return [42] * n
    else: 
        raise ValueError("kind must be 'random', 'sorted', 'reversed', or 'constant'")

# Бенчмарк і візуалізація

def benchmark(
    sizes=(10_000, 50_000, 100_000, 500_000),
    repeats=5,
    det_rule="middle",
    dataset="random",
    include_shuffle=False,  
    seed=42,
) -> Dict[str, List[Tuple[int, float]]]:
    """
    Повертає словник {label: [(n, avg_time), ...]}
    """
    results: Dict[str, List[Tuple[int, float]]] = { 
        "Рандомізований QuickSort": [],
        "Детермінований QuickSort": [],
    }
    if include_shuffle:
        results["Randomized (shuffle+deterministic)"] = []

    for n in sizes:
        r_times, d_times, s_times = [], [], []
        for r in range(repeats):
            rnd = random.Random(seed + 1000 * n + r)
            base = generate_array(n, dataset, rnd)

            # randomized pivot
            t0 = time.perf_counter()
            randomized_quick_sort(base)
            r_times.append(time.perf_counter() - t0)

            # deterministic pivot
            t0 = time.perf_counter()
            deterministic_quick_sort(base, rule=det_rule)
            d_times.append(time.perf_counter() - t0)

            if include_shuffle:
                t0 = time.perf_counter()
                randomized_quick_sort_shuffle(base, det_rule="median3")
                s_times.append(time.perf_counter() - t0)

        results["Рандомізований QuickSort"].append((n, sum(r_times) / repeats))
        results["Детермінований QuickSort"].append((n, sum(d_times) / repeats))
        if include_shuffle:
            results["Randomized (shuffle+deterministic)"].append((n, sum(s_times) / repeats))

        print(f"Розмір масиву: {n}")
        print(f"   Рандомізований QuickSort: {results['Рандомізований QuickSort'][-1][1]:.4f} секунд")
        print(f"   Детермінований QuickSort: {results['Детермінований QuickSort'][-1][1]:.4f} секунд\n")

    return results

def show_table_and_plot(
    results: Dict[str, List[Tuple[int, float]]],
    save_path="quicksort_comparison.png",
    title="Порівняння рандомізованого та детермінованого QuickSort",
):
    # Таблиця
    print("\nПІДСУМКОВА ТАБЛИЦЯ (середній час, сек):")   
    headers = ["Розмір"] + list(results.keys())
    print(f"{headers[0]:>10} | " + " | ".join([f"{h:>18}" for h in headers[1:]]))
    print("-" * (14 + 22 * (len(headers) - 1)))
    sizes = [n for n, _ in next(iter(results.values()))]
    for i, n in enumerate(sizes):
        row = [f"{n:>10}"]
        for label in results:
            row.append(f"{results[label][i][1]:>18.4f}")
        print(" | ".join(row))

    # Графік
    plt.figure(figsize=(7, 5))
    for label, series in results.items():
        xs = [n for n, _ in series]
        ys = [t for _, t in series]
        plt.plot(xs, ys, marker="o", label=label)

    plt.title(title)
    plt.xlabel("Розмір масиву")
    plt.ylabel("Середній час виконання (секунди)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=144)
    try:
        plt.show() 
    except Exception:
        pass
    print(f"\nГрафік збережено у файлі: {save_path}")

# Автоаналіз (короткі висновки)

def print_brief_analysis(results: Dict[str, List[Tuple[int, float]]]):
    labels = list(results.keys())
    if len(labels) < 2: 
        return
    det = results[labels[1]]
    rnd = results[labels[0]] 
    faster = sum(1 for i in range(len(det)) if det[i][1] < rnd[i][1])
    print("\nВисновки:")
    if faster >= len(det) // 2:
        print("- Детермінований QuickSort в середньому швидший на випадкових даних "
              f"({faster}/{len(det)} розмірів). Ймовірна причина — дешевший вибір pivot.")
    else:
        print("- Рандомізований QuickSort в середньому не повільніший/швидший на цих даних.")
    print("- Обидва алгоритми масштабуються близько лінійно з n·log n (очікувана поведінка).")
    print("- На відсортованих/адверсаріальних даних деякі детерміновані правила (first/last) "
          "можуть деградувати до O(n^2); рандомізація це згладжує.")

# CLI

def parse_args():
    p = argparse.ArgumentParser(description="Порівняння рандомізованого та детермінованого QuickSort.")
    p.add_argument("--sizes", type=str, default="10000,50000,100000,500000",
                   help="Список розмірів через кому (напр., 10000,50000,100000,500000)")
    p.add_argument("--repeats", type=int, default=5, help="Кількість повторів для середнього часу")
    p.add_argument("--det-rule", choices=["first", "last", "middle", "median3"], default="middle",
                   help="Правило вибору pivot для детермінованого QuickSort")
    p.add_argument("--dataset", choices=["random", "sorted", "reversed", "constant"],
                   default="random", help="Тип тестових даних") 
    p.add_argument("--include-shuffle", action="store_true",
                   help="Додати третій варіант: shuffle один раз + детермінований")
    p.add_argument("--seed", type=int, default=42, help="Зерно RNG")
    p.add_argument("--out", type=str, default="quicksort_comparison.png", help="Файл для графіка")
    return p.parse_args() 

def main():
    args = parse_args()
    sizes = tuple(int(x.strip()) for x in args.sizes.split(",") if x.strip())

    results = benchmark(
        sizes=sizes,
        repeats=args.repeats,
        det_rule=args.det_rule,  
        dataset=args.dataset,
        include_shuffle=args.include_shuffle,
        seed=args.seed,
    )
    show_table_and_plot(results, save_path=args.out)
    print_brief_analysis(results)

if __name__ == "__main__":
    main()
