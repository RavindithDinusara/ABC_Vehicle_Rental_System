"""
Hash-Based Search Algorithm
Builds a dictionary-based hash table using the selected
record attribute and retrieves all matching records.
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


def hash_search(data, search_key, search_value):
    """Find all records matching the specified search value."""
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []

    hash_table = {}
    try:
        for record in data:
            if not isinstance(record, dict):
                continue

            key = str(record.get(search_key, "")).strip().casefold()
            if not key:
                continue

            if key not in hash_table:
                hash_table[key] = []
            hash_table[key].append(record)

        return hash_table.get(target, [])

    except (TypeError, ValueError, AttributeError):
        return []