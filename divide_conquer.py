import math


# Merge two lists that are already sorted by y
def merge_by_y(left_y, right_y):

    merged = []
    i = 0
    j = 0

    while i < len(left_y) and j < len(right_y):

        if left_y[i]["y"] <= right_y[j]["y"]:
            merged.append(left_y[i])
            i += 1
        else:
            merged.append(right_y[j])
            j += 1

    # Add whatever is left over
    merged.extend(left_y[i:])
    merged.extend(right_y[j:])

    return merged


def solve(by_x, low, high, on_step=None):

    # Base case: three or fewer facilities
    if high - low + 1 <= 3:

        minimum = float('inf')
        closest_pair = None

        for i in range(low, high + 1):
            for j in range(i + 1, high + 1):

                dx = by_x[j]["x"] - by_x[i]["x"]
                dy = by_x[j]["y"] - by_x[i]["y"]

                distance = math.sqrt(dx**2 + dy**2)

                if distance < minimum:
                    minimum = distance
                    closest_pair = (by_x[i], by_x[j])

                # Optional: report the step to the simulation
                if on_step:
                    on_step({"kind": "base", "low": low, "high": high,
                             "a": by_x[i], "b": by_x[j], "distance": distance,
                             "pair": closest_pair, "minimum": minimum})

        by_y = sorted(by_x[low:high + 1], key=lambda f: f["y"])

        return closest_pair, minimum, by_y

    # Divide at the middle position
    mid = (low + high) // 2
    midline = by_x[mid]["x"]

    if on_step:
        on_step({"kind": "split", "low": low, "high": high, "mid": mid,
                 "midline": midline})

    left_pair, left_min, left_y = solve(by_x, low, mid, on_step)
    right_pair, right_min, right_y = solve(by_x, mid + 1, high, on_step)

    # Keep the better result from the two halves
    if left_min <= right_min:
        minimum = left_min
        closest_pair = left_pair
    else:
        minimum = right_min
        closest_pair = right_pair

    # Merge the two halves by y
    by_y = merge_by_y(left_y, right_y)

    # Build the strip around the midline
    strip = []

    for facility in by_y:
        if abs(facility["x"] - midline) < minimum:
            strip.append(facility)

    if on_step:
        on_step({"kind": "strip", "low": low, "high": high,
                 "midline": midline, "delta": minimum, "strip": strip,
                 "pair": closest_pair, "minimum": minimum})

    # Scan the strip for a closer cross-boundary pair
    for i in range(len(strip) - 1):

        j = i + 1

        while (j <= len(strip) - 1
               and strip[j]["y"] - strip[i]["y"] < minimum):

            dx = strip[j]["x"] - strip[i]["x"]
            dy = strip[j]["y"] - strip[i]["y"]

            distance = math.sqrt(dx**2 + dy**2)

            if distance < minimum:
                minimum = distance
                closest_pair = (strip[i], strip[j])

            if on_step:
                on_step({"kind": "strip_check", "low": low, "high": high,
                         "a": strip[i], "b": strip[j], "distance": distance,
                         "pair": closest_pair, "minimum": minimum})

            j += 1

    return closest_pair, minimum, by_y


def divide_and_conquer(facilities, on_step=None):

    # on_step is optional. simulation.py passes a function here to watch
    # each step; the tests and benchmarks leave it out.

    # Handle fewer than two facilities
    if len(facilities) < 2:
        return None, float('inf')

    # Validate facility records
    used_ids = set()

    for facility in facilities:

        if not isinstance(facility, dict):
            raise ValueError("Each facility must be a dictionary.")

        if not all(key in facility for key in
                   ("facility_id", "name", "x", "y")):
            raise ValueError("Facility record is missing required fields.")

        facility_id = facility["facility_id"]

        if type(facility_id) is not int:
            raise ValueError("Facility ID must be an integer.")

        if facility_id in used_ids:
            raise ValueError("Duplicate facility ID.")

        used_ids.add(facility_id)

        if not isinstance(facility["name"], str):
            raise ValueError("Facility name must be a string.")

        x = facility["x"]
        y = facility["y"]

        if (isinstance(x, bool) or isinstance(y, bool)
                or not isinstance(x, (int, float))
                or not isinstance(y, (int, float))):
            raise ValueError("Coordinates must be numeric.")

        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Coordinates must be finite.")

    # Sort once by x, breaking ties by y
    by_x = sorted(facilities, key=lambda f: (f["x"], f["y"]))

    closest_pair, minimum, by_y = solve(by_x, 0, len(by_x) - 1, on_step)

    return closest_pair, minimum
