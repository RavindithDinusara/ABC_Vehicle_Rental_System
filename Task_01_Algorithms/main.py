"""
Provides customer and vehicle record searching using
Linear Search, Binary Search and Hash-Based Search.
Also supports Add, Update and Delete operations.

Search algorithms are used to find records for:
  - Search  (menu 1)
  - Update  (menu 5)  → user picks algorithm to find matches
  - Delete  (menu 6)  → user picks algorithm to find matches

Add (menu 4) does not need a search because it just appends.
"""

from linear_search import linear_search, sort_records
from binary_search import binary_search
from hash_search import hash_search


# Sample customer records.
customers = [
    {"customer_id": "C001", "customer_name": "Kamal Perera", "phone": "0771234567"},
    {"customer_id": "C002", "customer_name": "Nimal Silva", "phone": "0712345678"},
    {"customer_id": "C003", "customer_name": "Amal Fernando", "phone": "0763456789"},
    {"customer_id": "C004", "customer_name": "Saman Jayasuriya", "phone": "0754567890"},
]

# Sample vehicle records.
vehicles = [
    {"registration_number": "CAB-1234", "vehicle_model": "Toyota Axio", "vehicle_type": "Car", "status": "Available"},
    {"registration_number": "CBB-5678", "vehicle_model": "Honda Vezel", "vehicle_type": "SUV", "status": "Rented"},
    {"registration_number": "CAD-9012", "vehicle_model": "Suzuki Alto", "vehicle_type": "Car", "status": "Available"},
    {"registration_number": "CBF-3456", "vehicle_model": "Toyota Aqua", "vehicle_type": "Car", "status": "Available"},
]


# ---------- CRUD OPERATIONS (independent of the search algorithm) ----------

def add_record(data, record, sort_key=None):
    """Add a new record and keep the dataset sorted."""
    if not isinstance(record, dict) or not record:
        return False
    if not isinstance(data, list):
        return False

    try:
        if sort_key is None:
            sort_key = next(iter(record))
        data.append(record)
        data[:] = sort_records(data, sort_key)
        return True
    except (TypeError, AttributeError, StopIteration):
        return False


def update_matching_records(data, matching, updated_fields, search_key):
    """Update the given matching records and re-sort the dataset."""
    if not matching or not updated_fields:
        return 0
    try:
        for record in matching:
            record.update(updated_fields)
        data[:] = sort_records(data, search_key)
        return len(matching)
    except (TypeError, AttributeError):
        return 0


def delete_matching_records(data, matching, search_key):
    """Delete the given matching records and re-sort the dataset."""
    if not matching:
        return 0
    try:
        removed = 0
        kept = []
        for record in data:
            if record in matching:
                removed += 1
            else:
                kept.append(record)
        data[:] = kept
        data[:] = sort_records(data, search_key)
        return removed
    except (TypeError, AttributeError):
        return 0


# ---------- DISPLAY FUNCTIONS ----------

def display_records(results):
    """Display all matching customer or vehicle records."""
    if not results:
        print("\nNo matching records found.")
        return

    print("\n" + "=" * 50)
    print(f"SEARCH RESULTS: {len(results)} RECORD(S) FOUND")
    print("=" * 50)

    for number, record in enumerate(results, start=1):
        print(f"\nRecord {number}")
        for key, value in record.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print("-" * 40)


def display_all_records():
    """Display all customer and vehicle records in sorted order."""
    print("\n========== CUSTOMER RECORDS ==========")
    display_records(sort_records(customers, "customer_id"))
    print("\n========== VEHICLE RECORDS ==========")
    display_records(sort_records(vehicles, "registration_number"))


# ---------- ALGORITHM SELECTION ----------

def select_algorithm():
    """Allow users to select a searching algorithm."""
    algorithms = {
        "1": {"name": "Linear Search", "search": linear_search},
        "2": {"name": "Binary Search", "search": binary_search},
        "3": {"name": "Hash-Based Search", "search": hash_search},
    }

    print("\nSELECT SEARCH ALGORITHM")
    print("1. Linear Search")
    print("2. Binary Search")
    print("3. Hash-Based Search")

    choice = input("Enter your choice: ").strip()

    if choice not in algorithms:
        print("\nInvalid algorithm selection.")
        return None
    return algorithms[choice]


# ---------- DATASET SELECTION ----------

def select_dataset():
    """Allow users to select customer or vehicle records."""
    print("\nSELECT DATASET")
    print("1. Customers")
    print("2. Vehicles")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        return customers, {"1": "customer_id", "2": "customer_name"}
    elif choice == "2":
        return vehicles, {"1": "registration_number", "2": "vehicle_model"}

    print("\nInvalid dataset selection.")
    return None, None


# ---------- SEARCH CRITERIA ----------

def select_search_field(search_fields):
    """Allow users to select a record attribute for searching."""
    print("\nSELECT SEARCH CRITERIA")
    for number, field in search_fields.items():
        print(f"{number}. {field.replace('_', ' ').title()}")

    choice = input("Enter your choice: ").strip()

    if choice not in search_fields:
        print("\nInvalid search criteria.")
        return None
    return search_fields[choice]


# ---------- SEARCH FUNCTION ----------

def search_records():
    """Execute the selected search algorithm on the chosen dataset."""
    algorithm_info = select_algorithm()
    if algorithm_info is None:
        return

    dataset, search_fields = select_dataset()
    if dataset is None:
        return

    search_key = select_search_field(search_fields)
    if search_key is None:
        return

    search_value = input(f"Enter {search_key.replace('_', ' ')}: ").strip()
    if not search_value:
        print("\nSearch value cannot be empty.")
        return

    results = algorithm_info["search"](dataset, search_key, search_value)
    display_records(results)


# ---------- AVAILABLE VEHICLE SEARCH ----------

def search_available_vehicles():
    """Display vehicles that are currently available for rental."""
    available_vehicles = []
    for vehicle in vehicles:
        if str(vehicle.get("status", "")).casefold() == "available":
            available_vehicles.append(vehicle)
    available_vehicles = sort_records(available_vehicles, "registration_number")
    print("\nAVAILABLE VEHICLES")
    display_records(available_vehicles)


# ---------- ADD RECORD UI (no algorithm needed) ----------

def add_record_ui():
    """Add a new customer or vehicle record."""
    print("\nSELECT DATASET TO ADD RECORD")
    print("1. Customers")
    print("2. Vehicles")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        dataset = customers
        record = {
            "customer_id": input("Enter Customer ID: ").strip(),
            "customer_name": input("Enter Customer Name: ").strip(),
            "phone": input("Enter Phone: ").strip(),
        }
    elif choice == "2":
        dataset = vehicles
        record = {
            "registration_number": input("Enter Registration Number: ").strip(),
            "vehicle_model": input("Enter Vehicle Model: ").strip(),
            "vehicle_type": input("Enter Vehicle Type: ").strip(),
            "status": input("Enter Status: ").strip(),
        }
    else:
        print("\nInvalid dataset selection.")
        return

    for value in record.values():
        if not value:
            print("\nAll fields are required. Record was not added.")
            return

    if add_record(dataset, record):
        print("\nRecord added successfully.")
        display_records([record])
    else:
        print("\nFailed to add record.")


# ---------- UPDATE RECORD UI (asks for search algorithm) ----------

def update_record_ui():
    """Update existing records — user picks the search algorithm to find them."""
    algorithm_info = select_algorithm()
    if algorithm_info is None:
        return

    dataset, search_fields = select_dataset()
    if dataset is None:
        return

    search_key = select_search_field(search_fields)
    if search_key is None:
        return

    search_value = input(f"Enter {search_key.replace('_', ' ')}: ").strip()
    if not search_value:
        print("\nSearch value cannot be empty.")
        return

    # Find matches using the user-selected search algorithm.
    matching = algorithm_info["search"](dataset, search_key, search_value)
    if not matching:
        print("\nNo matching records found.")
        return

    print(f"\nFound {len(matching)} matching record(s):")
    display_records(matching)

    if dataset is customers:
        fields_to_update = ["customer_id", "customer_name", "phone"]
    else:
        fields_to_update = ["registration_number", "vehicle_model", "vehicle_type", "status"]

    updated_fields = {}
    print("\nEnter new values (leave blank to keep the current value):")

    for field in fields_to_update:
        new_value = input(f"New {field.replace('_', ' ').title()}: ").strip()
        if new_value:
            updated_fields[field] = new_value

    if not updated_fields:
        print("\nNo changes specified. Update cancelled.")
        return

    count = update_matching_records(dataset, matching, updated_fields, search_key)

    if count > 0:
        print(f"\n{count} record(s) updated successfully.")
        # The same dicts were modified in place — display them directly.
        display_records(matching)
    else:
        print("\nFailed to update records.")


# ---------- DELETE RECORD UI (asks for search algorithm) ----------

def delete_record_ui():
    """Delete records — user picks the search algorithm to find them."""
    algorithm_info = select_algorithm()
    if algorithm_info is None:
        return

    dataset, search_fields = select_dataset()
    if dataset is None:
        return

    search_key = select_search_field(search_fields)
    if search_key is None:
        return

    search_value = input(f"Enter {search_key.replace('_', ' ')}: ").strip()
    if not search_value:
        print("\nSearch value cannot be empty.")
        return

    # Find matches using the user-selected search algorithm.
    matching = algorithm_info["search"](dataset, search_key, search_value)
    if not matching:
        print("\nNo matching records found.")
        return

    print(f"\nFound {len(matching)} matching record(s):")
    display_records(matching)

    confirm = input(f"\nDelete {len(matching)} record(s)? (yes/no): ").strip().lower()
    if confirm != "yes":
        print("\nDeletion cancelled.")
        return

    count = delete_matching_records(dataset, matching, search_key)

    if count > 0:
        print(f"\n{count} record(s) deleted successfully.")
    else:
        print("\nFailed to delete records.")


# ---------- MAIN MENU ----------

def main():
    """Run the search management application."""
    try:
        while True:
            print("\n" + "=" * 50)
            print("           ABC VEHICLE RENTALS")
            print("        SEARCH MANAGEMENT SYSTEM")
            print("=" * 50)

            print("1. Search Customer or Vehicle")
            print("2. Display All Records")
            print("3. View Available Vehicles")
            print("4. Add Record")
            print("5. Update Record")
            print("6. Delete Record")
            print("7. Exit")

            try:
                choice = input("\nEnter your choice: ").strip()
            except EOFError:
                print("\nInput stream closed. Exiting application.")
                break

            try:
                if choice == "1":
                    search_records()
                elif choice == "2":
                    display_all_records()
                elif choice == "3":
                    search_available_vehicles()
                elif choice == "4":
                    add_record_ui()
                elif choice == "5":
                    update_record_ui()
                elif choice == "6":
                    delete_record_ui()
                elif choice == "7":
                    print("\nThank you for using ABC Vehicle Rentals.")
                    print("Application closed successfully.")
                    break
                else:
                    print("\nInvalid menu option. Please try again.")

            except (KeyError, TypeError, AttributeError, ValueError) as error:
                print("\nA data or processing error occurred.")
                print(f"Details: {error}")
                print("Please try again.")

            except Exception as error:
                print("\nAn unexpected application error occurred.")
                print(f"Error type: {type(error).__name__}")
                print("The application will attempt to continue.")

    except KeyboardInterrupt:
        print("\n\nApplication interrupted by the user.")

    finally:
        print("\nABC Vehicle Rentals application terminated.")


if __name__ == "__main__":
    main()