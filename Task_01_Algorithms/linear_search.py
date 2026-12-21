"""
Linear Search Algorithm
Searches records sequentially and returns all records
that match the specified attribute and search value.
Also provides add, update and delete operations.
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


def add_record(data, record):
    """Add a new record to the dataset."""
    if not isinstance(record, dict) or not record:
        return False
    if not isinstance(data, list):
        return False
    try:
        data.append(record)
        return True
    except (TypeError, AttributeError):
        return False


def update_record(data, search_key, search_value, updated_fields):
    """Update all records matching the search value with new field values."""
    if not isinstance(updated_fields, dict) or not updated_fields:
        return 0
    matching = linear_search(data, search_key, search_value)
    if not matching:
        return 0
    try:
        for record in matching:
            for key, value in updated_fields.items():
                record[key] = value
        return len(matching)
    except (TypeError, AttributeError):
        return 0


def delete_record(data, search_key, search_value):
    """Delete all records matching the search value."""
    matching = linear_search(data, search_key, search_value)
    if not matching:
        return 0
    try:
        matching_ids = {id(record) for record in matching}
        original_length = len(data)
        data[:] = [record for record in data if id(record) not in matching_ids]
        return original_length - len(data)
    except (TypeError, AttributeError):
        return 0