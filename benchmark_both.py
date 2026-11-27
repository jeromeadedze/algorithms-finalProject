import csv
import math
import random
import statistics
import time
import tracemalloc

from brute_force import brute_force
from divide_conquer import divide_and_conquer, solve


# Generate random facilities
def generate_facilities(n):

    facilities = []

    for i in range(n):

        facility = {
            "facility_id": i + 1,
            "name": "Facility " + str(i + 1),
            "x": random.randint(0, 1000000),
            "y": random.randint(0, 1000000)
        }

        facilities.append(facility)

    return facilities


# Run an algorithm 5 times and return the median time
def median_time(algorithm, facilities):

    times = []

    for trial in range(5):

        start = time.perf_counter()

        pair, distance = algorithm(facilities)

        end = time.perf_counter()

        times.append(end - start)

    return statistics.median(times)


# Return the peak extra memory (in bytes) used by one run
def peak_memory(algorithm, facilities):

    tracemalloc.start()

    pair, distance = algorithm(facilities)

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return peak


# Return the peak memory (in bytes) of the divide-and-conquer pair search
# alone: the sort by x and the recursion, without validation
def dc_search_memory(facilities):

    tracemalloc.start()

    by_x = sorted(facilities, key=lambda f: (f["x"], f["y"]))
    closest_pair, minimum, by_y = solve(by_x, 0, len(by_x) - 1)

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return peak


# Return the memory (in bytes) used by the ID-validation set alone
def id_set_memory(facilities):

    tracemalloc.start()

    used_ids = set()

    for facility in facilities:
        used_ids.add(facility["facility_id"])

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return peak


# Each size doubles the one before it
# Brute force runs up to 4000; divide and conquer continues alone after that
both_sizes = [250, 500, 1000, 2000, 4000]
large_sizes = [8000, 16000, 32000, 64000, 128000]

random.seed(42)

rows = []
growth_rows = []

previous_brute = None
previous_dc = None

print("\nTIME: BRUTE FORCE VS DIVIDE AND CONQUER (median of 5 runs)")
print("n | pairs examined by brute force | brute force (s) | "
      "divide and conquer (s) | speed-up")

for n in both_sizes + large_sizes:

    # Both algorithms receive the same facilities
    test_facilities = generate_facilities(n)

    dc_seconds = median_time(divide_and_conquer, test_facilities)

    # Divide and conquer: growth since the previous size, and time / (n log n)
    if previous_dc is None:
        dc_ratio = "NA"
    else:
        dc_ratio = round(dc_seconds / previous_dc, 2)

    dc_normalised = round(dc_seconds / (n * math.log2(n)) * 1e9, 2)
    previous_dc = dc_seconds

    if n in both_sizes:

        brute_seconds = median_time(brute_force, test_facilities)

        # Check that both algorithms agree on this input
        brute_pair, brute_distance = brute_force(test_facilities)
        dc_pair, dc_distance = divide_and_conquer(test_facilities)
        assert brute_distance == dc_distance

        # Brute force: growth since the previous size, and time / n²
        if previous_brute is None:
            brute_ratio = "NA"
        else:
            brute_ratio = round(brute_seconds / previous_brute, 2)

        brute_normalised = round(brute_seconds / (n * n) * 1e9, 2)
        previous_brute = brute_seconds

        speed_up = round(brute_seconds / dc_seconds, 1)
        brute_time = f"{brute_seconds:.6f}"

    else:
        brute_time = "NA"
        speed_up = "NA"
        brute_ratio = "NA"
        brute_normalised = "NA"

    dc_time = f"{dc_seconds:.6f}"

    growth_rows.append([n, brute_ratio, brute_normalised,
                        dc_ratio, dc_normalised])

    # Memory: ID set alone, total peak, and the pair search
    id_set = id_set_memory(test_facilities)
    dc_peak = peak_memory(divide_and_conquer, test_facilities)
    dc_search = dc_search_memory(test_facilities)

    if n in both_sizes:
        brute_peak = peak_memory(brute_force, test_facilities)

        # Brute force keeps the ID set alive during its search,
        # so its search memory is the total minus the ID set
        brute_search = brute_peak - id_set
    else:
        brute_peak = "NA"
        brute_search = "NA"

    print(n, "|", n * (n - 1) // 2, "|", brute_time, "|",
          dc_time, "|", speed_up)

    rows.append([n, n * (n - 1) // 2, brute_time, dc_time, speed_up,
                 id_set, brute_peak, brute_search, dc_peak, dc_search])


print("\nGROWTH CHECK")
print("Brute force should take about 4 times longer when n doubles,")
print("and time / n² should stay roughly flat.")
print("Divide and conquer should take a little over 2 times longer,")
print("and time / (n log2 n) should stay roughly flat.")
print("n | brute force ratio | brute force ns per n² | "
      "divide and conquer ratio | divide and conquer ns per n log2 n")

for row in growth_rows:
    print(row[0], "|", row[1], "|", row[2], "|", row[3], "|", row[4])


print("\nMEMORY: PEAK EXTRA BYTES (one run each)")
print("n | ID set | brute force total | brute force search | "
      "divide and conquer total | divide and conquer search")

for row in rows:
    print(row[0], "|", row[5], "|", row[6], "|", row[7], "|",
          row[8], "|", row[9])


# Save every result to a CSV file
with open("benchmark_results.csv", "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow(["n", "pairs_examined_brute", "brute_seconds",
                     "dc_seconds", "speed_up", "id_set_bytes",
                     "brute_total_bytes", "brute_search_bytes",
                     "dc_total_bytes", "dc_search_bytes"])

    writer.writerows(rows)

with open("growth_results.csv", "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow(["n", "brute_ratio", "brute_ns_per_n_squared",
                     "dc_ratio", "dc_ns_per_n_log_n"])

    writer.writerows(growth_rows)

print("\nSaved benchmark_results.csv and growth_results.csv")
