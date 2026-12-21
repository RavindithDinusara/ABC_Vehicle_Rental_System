"""
Linear Search Algorithm
Searches records sequentially and returns all records
that match the specified attribute and search value.
"""

def linear_search(data, search_key, search_value):
    """Find all records matching the specified search value."""
    # Validate the search inputs.
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    
    if not target:
        return []
    results = []

    try:
        # Examine each record individually.
        for record in data:
            # Skip records that are not dictionaries.
            if not isinstance(record, dict):
                continue
            current_value = str(record.get(search_key, "")).strip().casefold()
            # Collect records with a matching, non-empty value.
            if current_value and current_value == target:
                results.append(record)

    except TypeError:
        return []

    return results