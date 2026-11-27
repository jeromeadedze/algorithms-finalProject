import random
import time

from brute_force import brute_force


# Generate random facilities
def generate_facilities(n):

    facilities = []

    for i in range(n):

        facility = {
            "facility_id": i + 1,
            "name": "Facility " + str(i + 1),
            "x": random.randint(0, 10000),
            "y": random.randint(0, 10000)
        }

        facilities.append(facility)

    return facilities


# Input sizes
sizes = [10, 100, 500, 1000, 2000]

random.seed(42)

print("\nBRUTE FORCE PERFORMANCE EXPERIMENT")

for n in sizes:

    test_facilities = generate_facilities(n)

    total_time = 0

    for trial in range(3):

        start = time.perf_counter()

        pair, distance = brute_force(test_facilities)

        end = time.perf_counter()

        total_time += end - start

    average_time = total_time / 3

    print("Number of facilities:", n)
    print("Pairs examined:", n * (n - 1) // 2)
    print("Average execution time:",
          round(average_time, 6), "seconds")
    print("----------------------------")