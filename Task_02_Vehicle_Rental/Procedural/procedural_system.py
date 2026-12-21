"""
ABC Vehicle Rentals - Procedural Management System
Demonstrates procedural programming and Linear Search.
"""

VALID_VEHICLE_TYPES = ("Car", "SUV", "Van", "Motorcycle", "Truck")

customers = [
    {"customer_id": "C001", "customer_name": "Kamal Perera", "phone": "0771234567"},
    {"customer_id": "C002", "customer_name": "Nimal Silva", "phone": "0712345678"},
]

vehicles = [
    {"registration_number": "CAB-1234", "vehicle_model": "Toyota Axio",
     "vehicle_type": "Car", "status": "Available", "rented_by": None},
    {"registration_number": "CBB-5678", "vehicle_model": "Honda Vezel",
     "vehicle_type": "SUV", "status": "Available", "rented_by": None},
    {"registration_number": "CAD-9012", "vehicle_model": "Suzuki Alto",
     "vehicle_type": "Car", "status": "Rented", "rented_by": "C002"},
]


# ------------------------- LINEAR SEARCH HELPERS -------------------------

def _get_value(record, key):
    """Read a field from either a dictionary or an object."""
    if isinstance(record, dict):
        return record.get(key)
    return getattr(record, key, None)


def linear_search_exact(data, search_key, search_value):
    """Return every record whose selected field exactly matches the value."""
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            raw_value = _get_value(record, search_key)
            if raw_value is not None:
                if str(raw_value).strip().casefold() == target:
                    results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


def linear_search_contains(data, search_key, search_value):
    """Return records whose selected field contains the search text."""
    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            raw_value = _get_value(record, search_key)
            if raw_value is not None:
                if target in str(raw_value).strip().casefold():
                    results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


def linear_search_any_field(data, fields, search_value):
    """Return records where at least one selected field contains the text."""
    if not fields or search_value is None:
        return []

    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            for field in fields:
                raw_value = _get_value(record, field)
                if raw_value is not None and target in str(raw_value).strip().casefold():
                    results.append(record)
                    break
    except (TypeError, AttributeError):
        return []
    return results


# ------------------------------ GENERAL HELPERS ------------------------------

def confirm(message):
    while True:
        answer = input(f"{message} (y/n): ").strip().casefold()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")


def canonical_vehicle_type(value):
    if not isinstance(value, str):
        return None
    for vehicle_type in VALID_VEHICLE_TYPES:
        if vehicle_type.casefold() == value.strip().casefold():
            return vehicle_type
    return None


def validate_customer_id(customer_id):
    if not customer_id:
        raise ValueError("Customer ID cannot be empty.")
    if not 3 <= len(customer_id) <= 10:
        raise ValueError("Customer ID must be 3-10 characters long.")
    if not customer_id[0].isalpha() or not customer_id.isalnum():
        raise ValueError("Customer ID must start with a letter and contain only letters and digits.")


def validate_name(name, label="Name"):
    if not name or not 2 <= len(name) <= 50:
        raise ValueError(f"{label} must be between 2 and 50 characters.")
    if any(not (char.isalpha() or char in " .'-") for char in name):
        raise ValueError(f"{label} contains an invalid character.")


def validate_phone(phone):
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Phone number must contain exactly 10 digits and start with 0.")


def validate_registration(registration):
    if not registration:
        raise ValueError("Vehicle registration cannot be empty.")
    parts = registration.split("-")
    if len(parts) != 2:
        raise ValueError("Registration must have the format AAA-1234.")
    prefix, digits = parts
    if not 2 <= len(prefix) <= 4 or not prefix.isalpha():
        raise ValueError("Registration prefix must contain 2-4 letters.")
    if not 3 <= len(digits) <= 5 or not digits.isdigit():
        raise ValueError("Registration suffix must contain 3-5 digits.")


def validate_model(model):
    if not model or not 2 <= len(model) <= 50:
        raise ValueError("Vehicle model must be between 2 and 50 characters.")
    if any(not (char.isalnum() or char in " -") for char in model):
        raise ValueError("Vehicle model may contain only letters, digits, spaces and hyphens.")


def find_customer(customer_id):
    matches = linear_search_exact(customers, "customer_id", customer_id)
    return matches[0] if matches else None


def find_vehicle(registration_number):
    matches = linear_search_exact(vehicles, "registration_number", registration_number)
    return matches[0] if matches else None


# ------------------------------ CUSTOMER OPERATIONS ------------------------------

def register_customer():
    print("\n========== CUSTOMER REGISTRATION ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        validate_customer_id(customer_id)
        if find_customer(customer_id):
            raise ValueError("Customer ID already exists.")

        customer_name = input("Enter customer name: ").strip()
        validate_name(customer_name, "Customer name")
        phone = input("Enter phone number: ").strip()
        validate_phone(phone)

        if not confirm(f"Register '{customer_name}' (ID: {customer_id})?"):
            print("Registration cancelled.")
            return

        customers.append({
            "customer_id": customer_id,
            "customer_name": customer_name,
            "phone": phone,
        })
        print("Customer registered successfully.")
    except ValueError as error:
        print(f"Registration error: {error}")


def update_customer():
    print("\n========== UPDATE CUSTOMER ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        customer = find_customer(customer_id)
        if customer is None:
            raise ValueError("Customer does not exist.")

        print(f"Current name: {customer['customer_name']}")
        new_name = input("New name (blank to keep): ").strip()
        print(f"Current phone: {customer['phone']}")
        new_phone = input("New phone (blank to keep): ").strip()

        if not new_name and not new_phone:
            print("No changes entered.")
            return
        if new_name:
            validate_name(new_name, "Customer name")
        if new_phone:
            validate_phone(new_phone)

        if confirm(f"Update customer {customer_id}?"):
            if new_name:
                customer["customer_name"] = new_name
            if new_phone:
                customer["phone"] = new_phone
            print("Customer updated successfully.")
        else:
            print("Update cancelled.")
    except ValueError as error:
        print(f"Update error: {error}")


def delete_customer():
    print("\n========== DELETE CUSTOMER ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        customer = find_customer(customer_id)
        if customer is None:
            raise ValueError("Customer does not exist.")

        active_rentals = linear_search_exact(vehicles, "rented_by", customer_id)
        if active_rentals:
            raise ValueError("Cannot delete a customer who has a rented vehicle.")

        if confirm(f"Delete {customer['customer_name']} ({customer_id})?"):
            customers.remove(customer)
            print("Customer deleted successfully.")
        else:
            print("Deletion cancelled.")
    except ValueError as error:
        print(f"Delete error: {error}")


# ------------------------------ VEHICLE OPERATIONS ------------------------------

def register_vehicle():
    print("\n========== VEHICLE REGISTRATION ==========")
    try:
        registration = input("Enter registration number: ").strip().upper()
        validate_registration(registration)
        if find_vehicle(registration):
            raise ValueError("Vehicle registration already exists.")

        model = input("Enter vehicle model: ").strip()
        validate_model(model)
        types_text = ", ".join(VALID_VEHICLE_TYPES)
        vehicle_type = canonical_vehicle_type(input(f"Vehicle type ({types_text}): "))
        if vehicle_type is None:
            raise ValueError(f"Vehicle type must be one of: {types_text}.")

        if confirm(f"Register {model} ({registration}) as {vehicle_type}?"):
            vehicles.append({
                "registration_number": registration,
                "vehicle_model": model,
                "vehicle_type": vehicle_type,
                "status": "Available",
                "rented_by": None,
            })
            print("Vehicle registered successfully.")
        else:
            print("Registration cancelled.")
    except ValueError as error:
        print(f"Registration error: {error}")


def update_vehicle():
    print("\n========== UPDATE VEHICLE ==========")
    try:
        registration = input("Enter registration number: ").strip().upper()
        vehicle = find_vehicle(registration)
        if vehicle is None:
            raise ValueError("Vehicle does not exist.")

        print(f"Current model: {vehicle['vehicle_model']}")
        new_model = input("New model (blank to keep): ").strip()
        print(f"Current type: {vehicle['vehicle_type']}")
        type_input = input("New type (blank to keep): ").strip()

        if not new_model and not type_input:
            print("No changes entered.")
            return
        if new_model:
            validate_model(new_model)

        new_type = None
        if type_input:
            new_type = canonical_vehicle_type(type_input)
            if new_type is None:
                raise ValueError(f"Vehicle type must be one of: {', '.join(VALID_VEHICLE_TYPES)}.")

        if confirm(f"Update vehicle {registration}?"):
            if new_model:
                vehicle["vehicle_model"] = new_model
            if new_type:
                vehicle["vehicle_type"] = new_type
            print("Vehicle updated successfully.")
        else:
            print("Update cancelled.")
    except ValueError as error:
        print(f"Update error: {error}")


def delete_vehicle():
    print("\n========== DELETE VEHICLE ==========")
    try:
        registration = input("Enter registration number: ").strip().upper()
        vehicle = find_vehicle(registration)
        if vehicle is None:
            raise ValueError("Vehicle does not exist.")
        if vehicle["status"] == "Rented":
            raise ValueError("Cannot delete a rented vehicle.")

        if confirm(f"Delete {vehicle['vehicle_model']} ({registration})?"):
            vehicles.remove(vehicle)
            print("Vehicle deleted successfully.")
        else:
            print("Deletion cancelled.")
    except ValueError as error:
        print(f"Delete error: {error}")


# ------------------------------ SEARCH AND DISPLAY ------------------------------

def display_vehicle(vehicle):
    print("-" * 40)
    print(f"Registration: {vehicle['registration_number']}")
    print(f"Model: {vehicle['vehicle_model']}")
    print(f"Type: {vehicle['vehicle_type']}")
    print(f"Status: {vehicle['status']}")
    print(f"Rented by: {vehicle['rented_by'] or 'None'}")


def search_vehicle():
    print("\n========== VEHICLE SEARCH ==========")
    print("1. Search by registration number")
    print("2. Search by vehicle model")
    choice = input("Enter choice: ").strip()
    fields = {"1": "registration_number", "2": "vehicle_model"}
    if choice not in fields:
        print("Invalid search option.")
        return

    search_value = input("Enter search value: ").strip()
    if not search_value:
        print("Search value cannot be empty.")
        return

    matches = linear_search_contains(vehicles, fields[choice], search_value)
    if not matches:
        print("No matching vehicles found.")
        return
    print(f"{len(matches)} vehicle(s) found.")
    for vehicle in matches:
        display_vehicle(vehicle)


def search_available_vehicles():
    print("\n========== AVAILABLE VEHICLES ==========")
    available = linear_search_exact(vehicles, "status", "Available")
    if not available:
        print("No vehicles are currently available.")
        return
    for vehicle in available:
        display_vehicle(vehicle)


def display_vehicles():
    print("\n========== VEHICLE INVENTORY ==========")
    if not vehicles:
        print("No vehicles registered.")
        return
    for vehicle in vehicles:
        display_vehicle(vehicle)


# ------------------------------ RENTAL OPERATIONS ------------------------------

def rent_vehicle():
    print("\n========== RENT A VEHICLE ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        customer = find_customer(customer_id)
        if customer is None:
            raise ValueError("Customer not found.")

        registration = input("Enter vehicle registration: ").strip().upper()
        vehicle = find_vehicle(registration)
        if vehicle is None:
            raise ValueError("Vehicle not found.")
        if vehicle["status"] != "Available":
            raise ValueError("Vehicle is not available for rental.")

        if confirm(f"Rent {vehicle['vehicle_model']} to {customer['customer_name']}?"):
            vehicle["status"] = "Rented"
            vehicle["rented_by"] = customer_id
            print("Vehicle rented successfully.")
        else:
            print("Rental cancelled.")
    except ValueError as error:
        print(f"Rental error: {error}")


def return_vehicle():
    print("\n========== RETURN A VEHICLE ==========")
    try:
        registration = input("Enter vehicle registration: ").strip().upper()
        vehicle = find_vehicle(registration)
        if vehicle is None:
            raise ValueError("Vehicle not found.")
        if vehicle["status"] != "Rented":
            raise ValueError("Vehicle is not currently rented.")

        if confirm(f"Return {vehicle['vehicle_model']} ({registration})?"):
            vehicle["status"] = "Available"
            vehicle["rented_by"] = None
            print("Vehicle returned successfully.")
        else:
            print("Return cancelled.")
    except ValueError as error:
        print(f"Return error: {error}")


# -------------------------------- MAIN MENU --------------------------------

def main():
    while True:
        print("\n" + "=" * 48)
        print("          ABC VEHICLE RENTALS")
        print("       PROCEDURAL MANAGEMENT SYSTEM")
        print("=" * 48)
        print("1. Register Customer")
        print("2. Register Vehicle")
        print("3. Search Vehicle")
        print("4. Search Available Vehicles")
        print("5. Rent Vehicle")
        print("6. Return Vehicle")
        print("7. Display All Vehicles")
        print("8. Update Customer")
        print("9. Delete Customer")
        print("10. Update Vehicle")
        print("11. Delete Vehicle")
        print("12. Exit")

        try:
            choice = input("Enter your choice: ").strip()
            actions = {
                "1": register_customer,
                "2": register_vehicle,
                "3": search_vehicle,
                "4": search_available_vehicles,
                "5": rent_vehicle,
                "6": return_vehicle,
                "7": display_vehicles,
                "8": update_customer,
                "9": delete_customer,
                "10": update_vehicle,
                "11": delete_vehicle,
            }
            if choice == "12":
                if confirm("Are you sure you want to exit?"):
                    print("Thank you for using ABC Vehicle Rentals.")
                    break
            elif choice in actions:
                actions[choice]()
            else:
                print("Invalid menu option. Please select 1-12.")
        except (EOFError, KeyboardInterrupt):
            print("\nApplication interrupted. Exiting.")
            break


if __name__ == "__main__":
    main()
