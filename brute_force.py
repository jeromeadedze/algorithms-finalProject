import math


def brute_force(facilities, on_step=None):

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

    # Initialize minimum distance
    minimum = float('inf')
    closest_pair = None

    # Examine every possible pair
    for i in range(len(facilities)):
        for j in range(i + 1, len(facilities)):

            facilities1 = facilities[i]
            facilities2 = facilities[j]

            x1 = facilities1["x"]
            y1 = facilities1["y"]

            x2 = facilities2["x"]
            y2 = facilities2["y"]

            # Calculate Euclidean distance
            dx = x2 - x1
            dy = y2 - y1

            distance = math.sqrt(dx**2 + dy**2)

            # Update the smallest distance
            if distance < minimum:
                minimum = distance
                closest_pair = (facilities1, facilities2)

            # Optional: report the step to the simulation
            if on_step:
                on_step({"kind": "compare", "a": facilities1,
                         "b": facilities2, "distance": distance,
                         "pair": closest_pair, "minimum": minimum})

    return closest_pair, minimum