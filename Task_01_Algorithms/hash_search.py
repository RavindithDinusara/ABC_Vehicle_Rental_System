
"""
Hash-Based Search Algorithm

Builds a dictionary-based hash table using the selected
record attribute and retrieves all matching records.
"""


def hash_search(data, search_key, search_value):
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

    hash_table = {}

    # Build the hash table using the selected attribute.
    for record in records:

        # Ignore records that are not dictionaries.
        if not isinstance(record, dict):
            continue

        key = str(
            record.get(search_key, "")
        ).strip().casefold()

        # Ignore missing or empty attributes.
        if not key:
            continue

        # Create a list for new hash keys.
        if key not in hash_table:
            hash_table[key] = []

        # Store records with duplicate keys together.
        hash_table[key].append(record)

    # Retrieve all records matching the target.
    return hash_table.get(target, [])
