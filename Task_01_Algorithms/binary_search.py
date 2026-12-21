"""
Binary Search Algorithm
Sorts records by the selected attribute and uses
a divide-and-conquer approach to find matching records.
Returns all records containing the specified value.
Also provides add, update and delete operations.
"""
def binary_search(data, search_key, search_value):
    #Find all records matching the specified search value
    # Validate the search inputs.
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []
    
    try:
        # Exclude invalid records before performing the search.
        valid_data = [record for record in data if isinstance(record, dict)]

        # Sort records by the selected attribute.
        sorted_data = sorted(
            valid_data,
            key=lambda record: str(
                record.get(search_key, "")
            ).strip().casefold()
        )
        low = 0
        high = len(sorted_data) - 1
        first_match = -1

        # Locate the first occurrence of the target value.
        while low <= high:
            mid = (low + high) // 2
            current_value = str(sorted_data[mid].get(search_key, "")).strip().casefold()

            if current_value == target:
                first_match = mid
                high = mid - 1
            elif current_value < target:
                low = mid + 1
            else:
                high = mid - 1

        # Return an empty list if no matching record exists.
        if first_match == -1:
            return []

        # Collect all records with the matching value.
        results = []
        index = first_match
        while index < len(sorted_data):
            current_value = str(sorted_data[index].get(search_key, "")).strip().casefold()
            if current_value != target:
                break
            results.append(sorted_data[index])
            index += 1
        return results

    except (TypeError, ValueError, AttributeError):
        return []

def add_record(data, record):
    #Add a new record to the dataset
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
    #Update all records matching the search value with new field values
    if not isinstance(updated_fields, dict) or not updated_fields:
        return 0
    matching = binary_search(data, search_key, search_value)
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
    #Delete all records matching the search value
    matching = binary_search(data, search_key, search_value)
    if not matching:
        return 0
    try:
        matching_ids = {id(record) for record in matching}
        original_length = len(data)
        data[:] = [record for record in data if id(record) not in matching_ids]
        return original_length - len(data)
    except (TypeError, AttributeError):
        return 0