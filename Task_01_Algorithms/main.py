from linear_search import linear_search
from binary_search import binary_search
from hash_search import hash_search

# CUSTOMER DATA
customers = [
    {"customer_id": "C001","customer_name": "Kamal Perera","phone": "0771234567"},
    {"customer_id": "C002","customer_name": "Nimal Silva","phone": "0712345678"},
    {"customer_id": "C003","customer_name": "Amara Fernando","phone": "0751234567"},
    {"customer_id": "C004","customer_name": "Saman Jayasuriya","phone": "0761234567"}
]

# VEHICLE DATA
vehicles = [
    {"registration_number": "CAB-1234","vehicle_model": "Toyota Axio","vehicle_type": "Car","status": "Available"},
    {"registration_number": "CBB-5678","vehicle_model": "Honda Vezel","vehicle_type": "SUV","status": "Rented"},
    {"registration_number": "CAD-9012","vehicle_model": "Suzuki Alto","vehicle_type": "Car","status": "Available"},
    {"registration_number": "CBF-3456","vehicle_model": "Toyota Aqua","vehicle_type": "Car","status": "Available"}
]

# GENERAL VALUE NORMALISATION
def normalise_value(value):
    # Convert values into a standard format for comparison
    if value is None:
        return ""
    return str(value).strip().casefold()

# CHECK FOR DUPLICATE IDENTIFIERS
def is_unique_identifier(records, field, new_value):
    # Check whether an identifier already exists in the dataset
    new_identifier = normalise_value(new_value)
    if not new_identifier:
        return False
    for record in records:
        if not isinstance(record, dict):
            continue
        existing_identifier = normalise_value(record.get(field))
        if existing_identifier == new_identifier:
            return False
    return True

# REGISTER CUSTOMER
def register_customer():
    # Collect and add a new customer record
    print("\n========== REGISTER CUSTOMER ==========")
    customer_id = input("Enter customer ID: ").strip()
    customer_name = input("Enter customer name: ").strip()
    phone = input("Enter phone number: ").strip()

    # Validate required customer details.
    if not customer_id or not customer_name or not phone:
        print("All customer details are required.")
        return
    # Prevent duplicate customer IDs.
    if not is_unique_identifier(customers, "customer_id", customer_id):
        print("Duplicate customer ID. Customer not added.")
        return
    customers.append({"customer_id": customer_id,"customer_name": customer_name,"phone": phone})
    print("Customer added successfully.")

# REGISTER VEHICLE
def register_vehicle():
    # Collect and add a new vehicle record
    print("\n========== REGISTER VEHICLE ==========")
    registration_number = input("Enter registration number: ").strip()
    vehicle_model = input("Enter vehicle model: ").strip()
    vehicle_type = input("Enter vehicle type: ").strip()

    # Validate required vehicle details.
    if not registration_number or not vehicle_model or not vehicle_type:
        print("All vehicle details are required.")
        return
    # Prevent duplicate vehicle registration numbers.
    if not is_unique_identifier(vehicles, "registration_number", registration_number):
        print("Duplicate registration number. Vehicle not added.")
        return
    vehicles.append({"registration_number": registration_number,"vehicle_model": vehicle_model,"vehicle_type": vehicle_type,"status": "Available"})
    print("Vehicle added successfully.")

# DISPLAY RECORDS
def display_records(records):
    # Display a list of matching records
    if not records:
        print("\nNo matching records found.")
        return
    print(f"\n{len(records)} record(s) found.")

    for index, record in enumerate(records, start=1):
        print(f"\nRecord {index}")
        for key, value in record.items():
            print(f"{key.replace('_', ' ').title()}: {value}")

def display_all_records(records, title):
    #Display all records in a selected dataset
    print(f"\n========== {title} ==========")
    if not records:
        print("No records available.")
        return
    display_records(records)

# SELECT SEARCH ALGORITHM
def select_algorithm():
    # Allow the user to select one of three search algorithms
    print("\n========== SEARCH ALGORITHMS ==========")
    print("1. Linear Search")
    print("2. Binary Search")
    print("3. Hash-Based Search")
    choice = input("Select a search algorithm: ").strip()
    algorithms = {"1": linear_search,"2": binary_search,"3": hash_search}
    return algorithms.get(choice)

# SELECT DATASET
def select_dataset():
    # Allow the user to select customer or vehicle records
    print("\n========== SELECT DATASET ==========")
    print("1. Customers")
    print("2. Vehicles")
    choice = input("Select a dataset: ").strip()
    if choice == "1":
        return customers, "Customer"
    elif choice == "2":
        return vehicles, "Vehicle"
    return None, None

# SELECT SEARCH ATTRIBUTE
def select_search_field(dataset_type):
    # Allow the user to select an attribute for searching
    if dataset_type == "Customer":
        print("\n========== CUSTOMER SEARCH ==========")
        print("1. Customer ID")
        print("2. Customer Name")
        fields = {"1": "customer_id","2": "customer_name"}
    else:
        print("\n========== VEHICLE SEARCH ==========")
        print("1. Vehicle Registration Number")
        print("2. Vehicle Model")
        fields = {"1": "registration_number","2": "vehicle_model"}
    choice = input("Select a search field: ").strip()
    return fields.get(choice)

# SEARCH CUSTOMER OR VEHICLE
def search_records():
    #Search customer or vehicle records using the selected algorithm
    # Select the search algorithm.
    algorithm = select_algorithm()
    if algorithm is None:
        print("Invalid search algorithm selection.")
        return
    # Select the dataset.
    dataset, dataset_type = select_dataset()
    if dataset is None:
        print("Invalid dataset selection.")
        return

    # Select the search attribute.
    search_key = select_search_field(dataset_type)
    if search_key is None:
        print("Invalid search field selection.")
        return

    # Get the search value.
    search_value = input("Enter the value to search: ").strip()
    if not search_value:
        print("Search value cannot be empty.")
        return

    # Execute the selected search algorithm.
    results = algorithm(dataset, search_key, search_value)
    display_records(results)


# SEARCH AVAILABLE VEHICLES
def search_available_vehicles():
    #Display available vehicles and filter them by vehicle type
    # Find vehicles whose status is Available.
    available_vehicles = [
        vehicle for vehicle in vehicles
        if normalise_value(vehicle.get("status")) == "available"
    ]
    if not available_vehicles:
        print("\nNo vehicles are currently available.")
        return

    # Get the available vehicle types.
    vehicle_types = sorted({
        vehicle.get("vehicle_type", "").strip()
        for vehicle in available_vehicles
        if isinstance(vehicle.get("vehicle_type"), str)
        and vehicle.get("vehicle_type").strip()
    }, key=str.casefold)
    print("\n========== AVAILABLE VEHICLES ==========")
    print("1. View All Available Vehicles")

    for index, vehicle_type in enumerate(vehicle_types, start=2):
        print(f"{index}. View Available {vehicle_type}s")

    choice = input("Select an option: ").strip()

    if choice == "1":
        display_records(available_vehicles)
        return

    # Filter available vehicles by the selected type.
    try:
        selected_index = int(choice) - 2
        if 0 <= selected_index < len(vehicle_types):
            selected_type = vehicle_types[selected_index]

            filtered_vehicles = [
                vehicle for vehicle in available_vehicles
                if normalise_value(vehicle.get("vehicle_type"))
                == normalise_value(selected_type)
            ]
            display_records(filtered_vehicles)
        else:
            print("Invalid vehicle type selection.")

    except ValueError:
        print("Please enter a valid number.")

# MAIN MENU
def main():
    # Run the ABC Vehicle Rentals application
    print("========================================")
    print("       ABC VEHICLE RENTALS SYSTEM")
    print("========================================")
    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Search Customer or Vehicle")
        print("2. View All Customers")
        print("3. View All Vehicles")
        print("4. Search Available Vehicles")
        print("5. Register New Customer")
        print("6. Register New Vehicle")
        print("7. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            search_records()
        elif choice == "2":
            display_all_records(customers, "CUSTOMER RECORDS")
        elif choice == "3":
            display_all_records(vehicles, "VEHICLE RECORDS")
        elif choice == "4":
            search_available_vehicles()
        elif choice == "5":
            register_customer()
        elif choice == "6":
            register_vehicle()
        elif choice == "7":
            print("\nThank you for using ABC Vehicle Rentals System.")
            break
        else:
            print("Invalid choice. Please select 1 to 7.")

# PROGRAM EXECUTION
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nApplication interrupted by the user.")