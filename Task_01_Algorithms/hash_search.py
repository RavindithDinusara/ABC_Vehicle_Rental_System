# Hasg search
def normalise_value(value):
    #Convert a value into a standard searchable format
    if value is None:
        return ""
    return str(value).strip().casefold()

def hash_search(data, search_key, search_value):
    #Find matching records & Validate search input
    if not isinstance(search_key, str) or not search_key.strip():
        return []
    if search_value is None:
        return []
    search_key = search_key.strip()
    target = normalise_value(search_value)
    if not target:
        return []
    # Create an empty hash table.
    hash_table = {}
    # Process each record in the dataset.
    try:
        for record in data:
            # Process only valid dictionary records.
            if isinstance(record, dict):
                # Get and normalise the selected attribute.
                attribute_value = normalise_value(record.get(search_key))
                # Add records with non-empty values to the hash table.
                if attribute_value:
                    if attribute_value not in hash_table:
                        hash_table[attribute_value] = []
                    hash_table[attribute_value].append(record)
    except TypeError:
        return []
    # Look up the search value in the hash table.
    if target in hash_table:
        return hash_table[target]
    return []