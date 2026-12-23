# Linear Search
def normalise_value(value):
    #Convert a value into a standard searchable format
    if value is None:
        return ""
    return str(value).strip().casefold()

def linear_search(data, search_key, search_value):
    #Find all matching records & Validate search input
    if not isinstance(search_key, str) or not search_key.strip():
        return []
    if search_value is None:
        return []
    search_key = search_key.strip()
    target = normalise_value(search_value)
    if not target:
        return []
    # Create an empty results list.
    results = []

    # Check each record in the dataset.
    try:
        for record in data:
            # Skip records that are not dictionaries.
            if not isinstance(record, dict):
                continue

            # Get and normalise the selected attribute.
            attribute_value = normalise_value(record.get(search_key))

            # Add matching records to the results list.
            if attribute_value == target:
                results.append(record)
    except TypeError:
        return []

    return results