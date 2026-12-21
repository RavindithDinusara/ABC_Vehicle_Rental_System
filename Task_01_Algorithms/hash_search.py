"""
Hash-Based Search Algorithm
Builds a dictionary-based hash table using the selected
record attribute and retrieves all matching records.
"""

def hash_search(data, search_key, search_value):
    """Find all records matching the specified search value."""
    # Validate the search inputs.
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []
    hash_table = {}

    try:
        # Build the hash table using the selected attribute.
        for record in data:

            # Skip records that are not dictionaries.
            if not isinstance(record, dict):
                continue

            key = str(record.get(search_key, "")).strip().casefold()

            # Ignore records with missing or empty attributes.
            if not key:
                continue

            # Store records under their corresponding hash keys.
            if key not in hash_table:
                hash_table[key] = []

            hash_table[key].append(record)

        # Retrieve all records matching the target value.
        return hash_table.get(target, [])

    except (TypeError, ValueError, AttributeError):
        return []