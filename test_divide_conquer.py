import math
import random

from brute_force import brute_force
from divide_conquer import divide_and_conquer

# Member 1's worked examples
# Each test has a name, the facilities, the accepted pairs, and the distance
test_cases = [
    ("Example 1: Unique closest pair", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lecture hall", "x": 4, "y": 0},
        {"facility_id": 3, "name": "Lab", "x": 5, "y": 2},
        {"facility_id": 4, "name": "Hostel", "x": 10, "y": 8}
    ], [{2, 3}], math.sqrt(5)),

    ("Example 2: Collinear facilities", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lecture hall", "x": 3, "y": 0},
        {"facility_id": 3, "name": "Lab", "x": 8, "y": 0},
        {"facility_id": 4, "name": "Hostel", "x": 9, "y": 0}
    ], [{3, 4}], 1),

    ("Example 3: Duplicate coordinates", [
        {"facility_id": 1, "name": "Library", "x": 2, "y": 3},
        {"facility_id": 2, "name": "Lecture hall", "x": 2, "y": 3},
        {"facility_id": 3, "name": "Lab", "x": 7, "y": 3}
    ], [{1, 2}], 0),

    ("Example 4: Tied minimum pairs", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lecture hall", "x": 2, "y": 0},
        {"facility_id": 3, "name": "Lab", "x": 0, "y": 2},
        {"facility_id": 4, "name": "Hostel", "x": 2, "y": 2}
    ], [{1, 2}, {1, 3}, {2, 4}, {3, 4}], 2),

    ("Example 5: Pair across the partition", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lecture hall", "x": 4, "y": 0},
        {"facility_id": 3, "name": "Lab", "x": 5, "y": 0},
        {"facility_id": 4, "name": "Hostel", "x": 9, "y": 0}
    ], [{2, 3}], 1),

    ("Exactly two facilities", [
        {"facility_id": 1, "name": "Library", "x": 1, "y": 2},
        {"facility_id": 2, "name": "Lab", "x": 2, "y": 3}
    ], [{1, 2}], math.sqrt(2)),

    ("Identical coordinates", [
        {"facility_id": 1, "name": "Library", "x": 4, "y": 4},
        {"facility_id": 2, "name": "Lab", "x": 4, "y": 4},
        {"facility_id": 3, "name": "Hostel", "x": 4, "y": 4}
    ], [{1, 2}, {1, 3}, {2, 3}], 0)
]

print("WORKED EXAMPLES")

for test_name, data, accepted_pairs, expected in test_cases:

    pair, distance = divide_and_conquer(data)
    brute_pair, brute_distance = brute_force(data)

    assert distance == expected
    assert distance == brute_distance
    assert {pair[0]["facility_id"], pair[1]["facility_id"]} in accepted_pairs

    print("\n" + test_name)
    print("Expected distance:", round(expected, 4))
    print("Brute force:", brute_pair[0]["name"], "and",
          brute_pair[1]["name"], "at", round(brute_distance, 4))
    print("Divide and conquer:", pair[0]["name"], "and",
          pair[1]["name"], "at", round(distance, 4))
    print("PASSED")


# Empty input test
print("\nBOUNDARY AND INVALID INPUTS")

pair, distance = divide_and_conquer([])

assert pair is None
print("Empty input : PASSED")


# Single facility test
single = [
    {"facility_id": 1, "name": "Library", "x": 1, "y": 2}
]

pair, distance = divide_and_conquer(single)

assert pair is None
print("Single facility : PASSED")


# Invalid input tests
invalid_tests = [
    ("Repeated identifier", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 1, "name": "Lab", "x": 2, "y": 3}
    ]),
    ("Missing coordinate", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lab", "x": 2}
    ]),
    ("Non-numeric coordinate", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lab", "x": "hello", "y": 3}
    ]),
    ("Infinite coordinate", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lab", "x": float("inf"), "y": 3}
    ])
]

for test_name, data in invalid_tests:
    try:
        divide_and_conquer(data)
        print(test_name, ": FAILED")
    except ValueError:
        print(test_name, ": PASSED")


# Generate random facilities of each type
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

        facility = {
            "facility_id": i + 1,
            "name": "Facility " + str(i + 1),
            "x": x,
            "y": y
        }

        facilities.append(facility)

    return facilities


# Compare with brute force
kinds = ["Random", "Clustered", "Collinear horizontal",
         "Collinear vertical", "Duplicate"]

sizes = [2, 3, 4, 5, 10, 100, 500, 1000]

random.seed(42)

print("\nCOMPARISON WITH BRUTE FORCE")

for kind in kinds:

    trials = 0

    for n in sizes:
        for trial in range(25):

            test_facilities = generate_facilities(kind, n)

            brute_pair, brute_distance = brute_force(test_facilities)
            pair, distance = divide_and_conquer(test_facilities)

            # Tied pairs may differ, so compare the distances
            assert distance == brute_distance
            assert pair[0]["facility_id"] != pair[1]["facility_id"]

            trials += 1

    print(kind, ":", trials, "trials, same minimum distance as brute force : PASSED")

print("\nALL TESTS COMPLETE")
