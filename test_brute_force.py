from brute_force import brute_force

facilities = [
    {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
    {"facility_id": 2, "name": "Lecture hall", "x": 4, "y": 0},
    {"facility_id": 3, "name": "Lab", "x": 5, "y": 2},
    {"facility_id": 4, "name": "Hostel", "x": 10, "y": 8}
]

pair, distance = brute_force(facilities)

print("Closest facilities:", pair[0]["name"],
      "and", pair[1]["name"])

print("Minimum distance:", distance)

# Additional test cases

test_cases = [
    ("Duplicate coordinates", [
        {"facility_id": 1, "name": "Library", "x": 1, "y": 1},
        {"facility_id": 2, "name": "Lab", "x": 1, "y": 1},
        {"facility_id": 3, "name": "Hostel", "x": 5, "y": 5}
    ]),

    ("Collinear coordinates", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lab", "x": 2, "y": 2},
        {"facility_id": 3, "name": "Hostel", "x": 4, "y": 4}
    ]),

    ("Tied minimum distances", [
        {"facility_id": 1, "name": "Library", "x": 0, "y": 0},
        {"facility_id": 2, "name": "Lab", "x": 2, "y": 0},
        {"facility_id": 3, "name": "Hostel", "x": 4, "y": 0}
    ])
]

for test_name, test_facilities in test_cases:

    pair, distance = brute_force(test_facilities)

    print("\nTest:", test_name)
    print("Closest facilities:", pair[0]["name"],
          "and", pair[1]["name"])
    print("Minimum distance:", distance)

    # Empty input test
pair, distance = brute_force([])

assert pair is None
print("Empty input: PASSED")


# Single facility test
single = [
    {"facility_id": 1, "name": "Library", "x": 0, "y": 0}
]

pair, distance = brute_force(single)

assert pair is None
print("Single facility: PASSED")


# Invalid input tests
invalid_tests = [
    ("Duplicate IDs", [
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
        brute_force(data)
        print(test_name, ": FAILED")
    except ValueError:
        print(test_name, ": PASSED")