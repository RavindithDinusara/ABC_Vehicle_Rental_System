#Hash-Based Search Algorithm.
#Builds dictionary-based hash table.all matching records using selected attribute.
def hash_search(data, search_key, search_value):
    # Validate search inputs
    if not search_key or search_value is None:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []
    hash_table = {}
    try:
        # Build hash table
        for record in data:
            # Ignore invalid records
            if not isinstance(record, dict):
                continue
            key = str(
                record.get(search_key, "")
            ).strip().casefold()
            # Ignore missing or empty attributes
            if not key:
                continue
            if key not in hash_table:
                hash_table[key] = []
            hash_table[key].append(record)
        # Retrieve matching records
        return hash_table.get(target, [])
    except (TypeError, ValueError, AttributeError):
        return []