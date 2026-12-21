
"""
Binary Search Algorithm

Sorts records by the selected attribute and uses
a divide-and-conquer approach to find matching records.

Returns all records containing the specified value.
"""


def binary_search(data, search_key, search_value):
    """Return all records matching the specified search value."""

    # Validate the search inputs.
    if not isinstance(search_key, str) or not search_key.strip():
        return []

    if search_value is None:
        return []

    target = str(search_value).strip().casefold()

    if not target:
        return []

    # Ensure that the supplied data is iterable.
    try:
        records = iter(data)
    except TypeError:
        return []

    # Exclude invalid records.
    valid_data = [
        record for record in records
        if isinstance(record, dict)
    ]

    # Sort records by the selected attribute.
    # Missing attributes are treated as empty strings.
    sorted_data = sorted(
        valid_data,
        key=lambda record: str(
            record.get(search_key, "")
        ).strip().casefold()
    )

    low = 0
    high = len(sorted_data) - 1
    first_match = -1

    # Locate the first occurrence of the target value.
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

    # Return an empty list if no matching record exists.
    if first_match == -1:
        return []

    # Collect all duplicate matching records.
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
