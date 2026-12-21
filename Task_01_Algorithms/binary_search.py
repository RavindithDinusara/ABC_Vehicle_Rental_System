"""
Binary Search Algorithm
Sorts records by the selected attribute and uses
a divide-and-conquer approach to find matching records.
Returns all records containing the specified value.
"""


def sort_records(data, search_key):
    """Return a new list of records sorted by the selected attribute."""
    def key_for(record):
        if not isinstance(record, dict):
            return ""
        return str(record.get(search_key, "")).strip().casefold()

    try:
        return sorted(data, key=key_for)
    except (TypeError, AttributeError):
        return []


def binary_search(data, search_key, search_value):
    """Find all records matching the specified search value."""
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []

    try:
        valid_data = [record for record in data if isinstance(record, dict)]

        def key_for(record):
            return str(record.get(search_key, "")).strip().casefold()

        sorted_data = sorted(valid_data, key=key_for)

        low = 0
        high = len(sorted_data) - 1
        first_match = -1

        while low <= high:
            mid = (low + high) // 2
            current_value = str(
                sorted_data[mid].get(search_key, "")
            ).strip().casefold()

            if current_value == target:
                first_match = mid
                high = mid - 1
            elif current_value < target:
                low = mid + 1
            else:
                high = mid - 1

        if first_match == -1:
            return []

        results = []
        index = first_match
        while index < len(sorted_data):
            current_value = str(
                sorted_data[index].get(search_key, "")
            ).strip().casefold()

            if current_value != target:
                break

            results.append(sorted_data[index])
            index += 1

        return results

    except (TypeError, ValueError, AttributeError):
        return []