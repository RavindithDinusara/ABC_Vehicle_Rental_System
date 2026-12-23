# Binary Search
def normalise_value(value):
    # Convert a value into a standard searchable format
    if value is None:
        return ""
    return str(value).strip().casefold()

def binary_search(data, search_key, search_value):
    # Find all matching records & validate search inputs
    if not isinstance(search_key, str) or not search_key.strip():
        return []
    if search_value is None:
        return []
    search_key = search_key.strip()
    target = normalise_value(search_value)
    if not target:
        return []
    # Create a list containing only valid records.
    try:
        valid_records = [
            record for record in data
            if isinstance(record, dict)
        ]
    except TypeError:
        return []
    # Sort records by the selected attribute.
    sorted_records = sorted(valid_records,key=lambda record: normalise_value(record.get(search_key)))
    # Set the initial search boundaries.
    low = 0
    high = len(sorted_records) - 1
    found_index = -1
    # Perform binary search.
    while low <= high:
        middle = (low + high) // 2
        middle_value = normalise_value(sorted_records[middle].get(search_key))
        if middle_value == target:
            found_index = middle
            break
        elif middle_value < target:
            low = middle + 1
        else:
            high = middle - 1
    # Return an empty list when no match is found.
    if found_index == -1:
        return []
    # Collect matching records to the left and right.
    results = []
    index = found_index
    # Check matching records on the left side.
    while index >= 0:
        current_value = normalise_value(sorted_records[index].get(search_key))
        if current_value == target:
            results.append(sorted_records[index])
            index -= 1
        else:
            break
    # Reverse the left-side results to maintain sorted order.
    results.reverse()
    # Check matching records on the right side.
    index = found_index + 1
    while index < len(sorted_records):
        current_value = normalise_value(sorted_records[index].get(search_key))
        if current_value == target:
            results.append(sorted_records[index])
            index += 1
        else:
            break
    return results