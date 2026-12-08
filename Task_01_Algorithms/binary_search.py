#Binary Search Algorithm.
#Sorts records by selected attribute and uses divide-and-conquer to locate records.
def binary_search(data, search_key, search_value):
    # Validate search inputs
    if not search_key or search_value is None:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []
    try:
        # Ignore invalid records
        valid_data = [
            record for record in data
            if isinstance(record, dict)
        ]
        # Sort records by selected attribute
        sorted_data = sorted(
            valid_data,
            key=lambda record: str(
                record.get(search_key, "")
            ).strip().casefold()
        )
        low = 0
        high = len(sorted_data) - 1
        first_match = -1
        # Find the first matching record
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
        # Collect all duplicate matches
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