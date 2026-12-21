"""
Linear Search Algorithm
Searches records sequentially and returns all records
that match the specified attribute and search value.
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


def linear_search(data, search_key, search_value):
    """Find all records matching the specified search value."""
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            if not isinstance(record, dict):
                continue
            current_value = str(record.get(search_key, "")).strip().casefold()
            if current_value and current_value == target:
                results.append(record)
    except TypeError:
        return []

    return results