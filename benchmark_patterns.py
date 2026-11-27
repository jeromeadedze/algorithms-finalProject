"""
Timing by input pattern, and the optional extension.

Part 1 times both algorithms on the five input patterns used in
test_divide_conquer.py: random, clustered, horizontal line, vertical line
and duplicate coordinates.

Part 2 (optional extension) compares two ways of getting the strip in
y order:
  maintained  our divide_conquer.py: each call returns its facilities
              sorted by y and the parent merges them, O(n log n) overall
  re-sorted   a variant in which every call sorts its whole range by y,
              O(n log^2 n) overall

Run:  python3 benchmark_patterns.py
Writes pattern_results.csv and extension_results.csv.
"""

import csv
import functools
import math
import platform
import random
import statistics
import time

from brute_force import brute_force
from divide_conquer import divide_and_conquer, solve

PATTERNS = ["Random", "Clustered", "Collinear horizontal",
            "Collinear vertical", "Duplicate"]
BRUTE_SIZES = [1000, 2000]
DC_SIZES = [1000, 2000, 4000, 8000, 16000, 32000]
EXTENSION_SIZES = [1000, 4000, 16000, 64000]
RUNS = 5


# Same generators as test_divide_conquer.py
def generate_facilities(kind, n):
    facilities = []
    for i in range(n):
        if kind == "Random":
            x = random.uniform(0, 10000)
            y = random.uniform(0, 10000)
        elif kind == "Clustered":
            center = random.choice([1000, 5000, 9000])
            x = center + random.uniform(-5, 5)
            y = center + random.uniform(-5, 5)
        elif kind == "Collinear horizontal":
            x = random.randint(0, 100000)
            y = 5
        elif kind == "Collinear vertical":
            x = 5
            y = random.randint(0, 100000)
        else:
            x = random.randint(0, 5)
            y = random.randint(0, 5)
        facilities.append({"facility_id": i + 1, "name": "Facility " + str(i + 1),
                           "x": x, "y": y})
    return facilities


def median_time(function, facilities):
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        function(facilities)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def distance(a, b):
    return math.sqrt((b["x"] - a["x"]) ** 2 + (b["y"] - a["y"]) ** 2)


# Re-sorting variant for the extension: same split and strip scan as
# divide_conquer.py, but each call sorts its whole range by y instead of
# merging y-sorted halves returned by its children.
def solve_resort(by_x, low, high):
    if high - low + 1 <= 3:
        minimum, pair = float("inf"), None
        for i in range(low, high + 1):
            for j in range(i + 1, high + 1):
                d = distance(by_x[i], by_x[j])
                if d < minimum:
                    minimum, pair = d, (by_x[i], by_x[j])
        return pair, minimum

    mid = (low + high) // 2
    midline = by_x[mid]["x"]
    left_pair, left_min = solve_resort(by_x, low, mid)
    right_pair, right_min = solve_resort(by_x, mid + 1, high)
    if left_min <= right_min:
        pair, minimum = left_pair, left_min
    else:
        pair, minimum = right_pair, right_min

    by_y = sorted(by_x[low:high + 1], key=lambda f: f["y"])   # the repeated sort
    strip = [f for f in by_y if abs(f["x"] - midline) < minimum]
    for i in range(len(strip) - 1):
        j = i + 1
        while j < len(strip) and strip[j]["y"] - strip[i]["y"] < minimum:
            d = distance(strip[i], strip[j])
            if d < minimum:
                minimum, pair = d, (strip[i], strip[j])
            j += 1
    return pair, minimum


# Count the y-comparisons each approach makes, independent of the machine.
# Both approaches sort each base case (3 or fewer facilities) by y.
# Above that, maintained merges the children's y-sorted lists, one
# comparison per merge step, while re-sorted sorts the whole range again.
def count_y_comparisons(by_x):
    counts = {"maintained": 0, "resorted": 0}

    def counting_sort(items, key):
        def compare(a, b):
            counts[key] += 1
            return (a["y"] > b["y"]) - (a["y"] < b["y"])
        return sorted(items, key=functools.cmp_to_key(compare))

    def walk(low, high):
        group = by_x[low:high + 1]
        if len(group) <= 3:
            counting_sort(group, "resorted")
            return counting_sort(group, "maintained")
        mid = (low + high) // 2
        left, right = walk(low, mid), walk(mid + 1, high)
        merged, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            counts["maintained"] += 1
            if left[i]["y"] <= right[j]["y"]:
                merged.append(left[i]); i += 1
            else:
                merged.append(right[j]); j += 1
        merged += left[i:] + right[j:]
        counting_sort(group, "resorted")
        return merged

    walk(0, len(by_x) - 1)
    return counts


# Both versions of the search start from the same list sorted by x;
# validation and the sort by x are left out because they are identical.
def search_maintained(by_x):
    pair, minimum, _ = solve(by_x, 0, len(by_x) - 1)
    return pair, minimum


def search_resorted(by_x):
    return solve_resort(by_x, 0, len(by_x) - 1)


if __name__ == "__main__":
    random.seed(42)
    print(f"Python {platform.python_version()} on {platform.platform()}")
    print(f"Median of {RUNS} runs\n")

    # ---- Part 1: patterns
    pattern_rows = []
    print("PART 1: TIME BY INPUT PATTERN (seconds)")
    print("pattern | n | brute force | divide and conquer | dc ratio | dc ns per n log2 n")
    for kind in PATTERNS:
        previous = None
        for n in DC_SIZES:
            facilities = generate_facilities(kind, n)
            dc = median_time(divide_and_conquer, facilities)
            ratio = round(dc / previous, 2) if previous else "NA"
            previous = dc
            ns = round(dc / (n * math.log2(n)) * 1e9, 1)
            if n in BRUTE_SIZES:
                bf = median_time(brute_force, facilities)
                assert brute_force(facilities)[1] == divide_and_conquer(facilities)[1]
                bf_text = f"{bf:.6f}"
            else:
                bf_text = "NA"
            pattern_rows.append([kind, n, bf_text, f"{dc:.6f}", ratio, ns])
            print(kind, "|", n, "|", bf_text, "|", f"{dc:.6f}", "|", ratio, "|", ns)

    with open("pattern_results.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["pattern", "n", "brute_seconds", "dc_seconds", "dc_ratio",
                         "dc_ns_per_n_log_n"])
        writer.writerows(pattern_rows)

    # ---- Part 2: maintained y order against re-sorting
    extension_rows = []
    print("\nPART 2: MAINTAINED Y ORDER VS RE-SORTING EACH STRIP (random input)")
    print("n | maintained s | re-sorted s | time ratio | "
          "maintained y-comparisons | re-sorted y-comparisons | comparison ratio")
    for n in EXTENSION_SIZES:
        facilities = generate_facilities("Random", n)
        by_x = sorted(facilities, key=lambda f: (f["x"], f["y"]))
        assert search_resorted(by_x)[1] == search_maintained(by_x)[1]
        kept = median_time(search_maintained, by_x)
        resorted = median_time(search_resorted, by_x)
        c = count_y_comparisons(by_x)
        row = [n, f"{kept:.6f}", f"{resorted:.6f}", round(resorted / kept, 2),
               c["maintained"], c["resorted"],
               round(c["resorted"] / c["maintained"], 1)]
        extension_rows.append(row)
        print(*row, sep=" | ")

    with open("extension_results.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["n", "maintained_seconds", "resorted_seconds", "time_ratio",
                         "maintained_y_comparisons", "resorted_y_comparisons",
                         "comparison_ratio"])
        writer.writerows(extension_rows)

    print("\nSaved pattern_results.csv and extension_results.csv")
