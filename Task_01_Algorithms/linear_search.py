#Linear Search Algorithm.
#Searches records sequentially and returns all matching records.

def linear_search(data, search_key, search_value):
    # Validate search inputs
    if not search_key or search_value is None:
        return []
    target = str(search_value).strip().casefold()

    if not target:
        return []
    results = []
    try:
        for record in data:
            # Ignore invalid records
            if not isinstance(record, dict):
                continue

            current_value = str(
                record.get(search_key, "")
            ).strip().casefold()

            # Ignore missing or empty values
            if current_value and current_value == target:
                results.append(record)
    except TypeError:
        return []
    return results