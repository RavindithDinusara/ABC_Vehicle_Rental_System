"""
Linear Search Algorithm
Searches records sequentially and returns all records
matching the specified attribute and search value.
"""
def linear_search(data, search_key, search_value):
    #Return all records matching the specified search value
    # Validate the search inputs.
    if not isinstance(search_key, str) or not search_key.strip():
        return []
    if search_value is None:
        return []
    target = str(search_value).strip().casefold()

    if not target:
        return []
    results = []
    # Ensure that the supplied data is iterable.
    try:
        records = iter(data)
    except TypeError:
        return []

    # Examine each record individually.
    for record in records:
        # Ignore records that are not dictionaries.
        if not isinstance(record, dict):
            continue
        # Retrieve and normalize the selected attribute.
        current_value = str(record.get(search_key, "")).strip().casefold()
        # Collect every matching record.
        if current_value and current_value == target:
            results.append(record)
    return results