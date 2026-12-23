"""Công cụ đo số phép so sánh của ba thuật toán sắp xếp cho nhóm hạ tầng Lazada."""
import random

KINDS = ["xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược"]
NAMES = {"selection": "Selection", "bubble": "Bubble", "insertion": "Insertion"}


def _selection_sort_count(work):
    """Selection sort tại chỗ trên work; trả về số phép so sánh hai phần tử."""
    total_items = len(work)
    comparisons = 0
    for i in range(total_items - 1):
        min_index = i
        for j in range(i + 1, total_items):
            comparisons += 1
            if work[j] < work[min_index]:
                min_index = j
        work[i], work[min_index] = work[min_index], work[i]
    return comparisons


def _bubble_sort_count(work):
    """Bubble sort có cờ dừng sớm tại chỗ trên work; trả về số phép so sánh hai phần tử."""
    total_items = len(work)
    comparisons = 0
    for i in range(total_items - 1):
        swapped = False
        for j in range(total_items - 1 - i):
            comparisons += 1
            if work[j] > work[j + 1]:
                work[j], work[j + 1] = work[j + 1], work[j]
                swapped = True
        if not swapped:
            break
    return comparisons


def _insertion_sort_count(work):
    """Insertion sort tại chỗ trên work; đếm cả phép so sánh không dịch làm vòng dừng."""
    total_items = len(work)
    comparisons = 0
    for i in range(1, total_items):
        key = work[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if work[j] > key:
                work[j + 1] = work[j]
                j -= 1
            else:
                break
        work[j + 1] = key
    return comparisons


def make_data(kind, n, seed=15):
    """List n giá thuộc loại kind, luôn giống nhau với cùng (kind, n, seed); loại sai thì ValueError."""
    if kind not in KINDS:
        raise ValueError(f"Loại dữ liệu không hợp lệ: {kind}")

    base = random.Random(seed).sample(range(max(1000, 10 * n)), n)
    if kind == "xáo trộn":
        return base

    # Tự sắp xếp tăng dần bằng Insertion sort (không dùng sort()/sorted())
    ordered = base[:]
    _insertion_sort_count(ordered)
    if kind == "đã xếp":
        return ordered
    if kind == "xếp ngược":
        return ordered[::-1]

    # Loại "gần xếp xong": đổi chỗ 5 cặp kề nhau bằng bộ sinh ngẫu nhiên riêng seed + 1
    if n >= 2:
        rng = random.Random(seed + 1)
        for _ in range(5):
            idx = rng.randrange(n - 1)
            ordered[idx], ordered[idx + 1] = ordered[idx + 1], ordered[idx]
    return ordered


def count(algorithm, data):
    """Số phép so sánh hai phần tử khi xếp một BẢN CHÉP của data; tên sai thì ValueError."""
    if algorithm not in NAMES:
        raise ValueError(f"Thuật toán không hợp lệ: {algorithm}")
    work = list(data)
    if algorithm == "selection":
        return _selection_sort_count(work)
    if algorithm == "bubble":
        return _bubble_sort_count(work)
    return _insertion_sort_count(work)


def growth(algorithm, kind, n):
    """Dòng "4950 -> 19900 (×4.02)": số đếm với n và 2n; n < 2 thì "Không đủ dữ liệu"."""
    if algorithm not in NAMES:
        raise ValueError(f"Thuật toán không hợp lệ: {algorithm}")
    if kind not in KINDS:
        raise ValueError(f"Loại dữ liệu không hợp lệ: {kind}")
    if n < 2:
        return "Không đủ dữ liệu"

    count_n = count(algorithm, make_data(kind, n))
    count_2n = count(algorithm, make_data(kind, 2 * n))
    ratio = count_2n / count_n
    return f"{count_n} -> {count_2n} (×{ratio:.2f})"


def recommend(n):
    """Mỗi loại dữ liệu một dòng: loại, ba số đếm, thuật toán nên dùng."""
    algorithms = ("selection", "bubble", "insertion")
    lines = []
    for kind in KINDS:
        sample = make_data(kind, n)
        counts = [count(alg, sample) for alg in algorithms]
        min_count = min(counts)
        winners = [NAMES[alg] for alg, c in zip(algorithms, counts) if c == min_count]
        verdict = "như nhau" if len(winners) == 3 else " hoặc ".join(winners)
        lines.append(f"{kind}: {counts[0]} / {counts[1]} / {counts[2]} -> {verdict}")
    return lines


if __name__ == "__main__":
    print("\n".join(recommend(100)))
    print("Insertion, gần xếp xong:", growth("insertion", "gần xếp xong", 100))
    print("Selection, đã xếp:", growth("selection", "đã xếp", 100))
    print("n = 1:", growth("bubble", "xáo trộn", 1))
    data = make_data("xáo trộn", 5)
    print(data, count("bubble", data), data)
    for bad in (("heap", data), ("insertion", None)):
        try:
            print(count(*bad) if bad[1] is not None else make_data("ngẫu nhiên", 5))
        except ValueError as error:
            print(error)
