# Procedural V_Rental — linear search defined and used in this file

# ---------- LINEAR SEARCH HELPERS ----------

def linear_search_exact(data, search_key, search_value):
    """Find all records where search_key == search_value (case-insensitive)."""
    if not search_key or search_value is None:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            if isinstance(record, dict):
                raw = record.get(search_key, "")
            else:
                raw = getattr(record, search_key, "")
            if raw is None:
                continue
            current = str(raw).strip().casefold()
            if current and current == target:
                results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


def linear_search_contains(data, search_key, search_value):
    """Find all records where search_key contains search_value (case-insensitive)."""
    if not search_key:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            if isinstance(record, dict):
                raw = record.get(search_key, "")
            else:
                raw = getattr(record, search_key, "")
            if raw is None:
                continue
            if target in str(raw).casefold():
                results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


def linear_search_any_field(data, fields, search_value):
    """Find all records where ANY field contains search_value (case-insensitive)."""
    if not fields:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            matched = False
            for field in fields:
                if isinstance(record, dict):
                    raw = record.get(field, "")
                else:
                    raw = getattr(record, field, "")
                if raw is None:
                    continue
                if target in str(raw).casefold():
                    matched = True
                    break
            if matched:
                results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


# GLOBAL DATA
customers = [
    {"customer_id": "C001", "customer_name": "Kamal Perera", "phone": "0771234567"},
    {"customer_id": "C002", "customer_name": "Nimal Silva", "phone": "0712345678"}
]

vehicles = [
    {"registration_number": "CAB-1234", "vehicle_model": "Toyota Axio", "vehicle_type": "Car", "status": "Available", "rented_by": None},
    {"registration_number": "CBB-5678", "vehicle_model": "Honda Vezel", "vehicle_type": "SUV", "status": "Available", "rented_by": None},
    {"registration_number": "CAD-9012", "vehicle_model": "Suzuki Alto", "vehicle_type": "Car", "status": "Rented", "rented_by": "C002"}
]

VALID_VEHICLE_TYPES = ("Car", "SUV", "Van", "Motorcycle", "Truck")


# ---------- HELPERS ----------

def confirm(message):
    while True:
        answer = input(f"{message} (y/n): ").strip().lower()
        if answer == "y" or answer == "yes":
            return True
        if answer == "n" or answer == "no":
            return False
        print("Please enter 'y' or 'n'.")


def find_customer(customer_id):
    """Return the matching customer dict, or None (uses linear search)."""
    matches = linear_search_exact(customers, "customer_id", customer_id)
    if matches:
        return matches[0]
    return None


def find_vehicle(registration_number):
    """Return the matching vehicle dict, or None (uses linear search)."""
    matches = linear_search_exact(vehicles, "registration_number", registration_number)
    if matches:
        return matches[0]
    return None


def canonical_vehicle_type(value):
    for t in VALID_VEHICLE_TYPES:
        if t.lower() == value.lower():
            return t
    return None


def validate_customer_id(customer_id):
    if not customer_id:
        raise ValueError("Customer ID cannot be empty.")
    if len(customer_id) < 3 or len(customer_id) > 10:
        raise ValueError("Customer ID must be 3-10 characters long.")
    if not customer_id[0].isalpha():
        raise ValueError("Customer ID must start with a letter.")
    if not customer_id.isalnum():
        raise ValueError("Customer ID can only contain letters and digits.")


def validate_name(name, label="Name"):
    if not name:
        raise ValueError(f"{label} cannot be empty.")
    if len(name) < 2 or len(name) > 50:
        raise ValueError(f"{label} must be between 2 and 50 characters.")
    for ch in name:
        if not (ch.isalpha() or ch == " " or ch == "." or ch == "'" or ch == "-"):
            raise ValueError(f"{label} contains an invalid character: {ch}")


def validate_phone(phone):
    if len(phone) != 10:
        raise ValueError("Phone number must contain exactly 10 digits.")
    if not phone.isdigit():
        raise ValueError("Phone number must contain digits only.")
    if not phone.startswith("0"):
        raise ValueError("Phone number must start with 0.")


def validate_registration(registration):
    if not registration:
        raise ValueError("Vehicle registration cannot be empty.")
    parts = registration.split("-")
    if len(parts) != 2:
        raise ValueError("Registration must have the format AAA-1234.")
    prefix = parts[0]
    digits = parts[1]
    if len(prefix) < 2 or len(prefix) > 4:
        raise ValueError("Registration prefix must be 2-4 letters.")
    if not prefix.isalpha():
        raise ValueError("Registration prefix must contain letters only.")
    if len(digits) < 3 or len(digits) > 5:
        raise ValueError("Registration suffix must be 3-5 digits.")
    if not digits.isdigit():
        raise ValueError("Registration suffix must contain digits only.")


def validate_model(model):
    if not model:
        raise ValueError("Vehicle model cannot be empty.")
    if len(model) < 2 or len(model) > 50:
        raise ValueError("Vehicle model must be between 2 and 50 characters.")
    for ch in model:
        if not (ch.isalnum() or ch == " " or ch == "-"):
            raise ValueError(f"Vehicle model contains an invalid character: {ch}")


# ---------- CUSTOMER REGISTRATION ----------

def register_customer():
    print("\n========== CUSTOMER REGISTRATION ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        validate_customer_id(customer_id)

        if find_customer(customer_id) is not None:
            raise ValueError("Customer ID already exists.")

        customer_name = input("Enter customer name: ").strip()
        validate_name(customer_name, "Customer name")

        phone = input("Enter phone number: ").strip()
        validate_phone(phone)

        if not confirm(f"Register customer '{customer_name}' (ID: {customer_id})?"):
            print("Registration cancelled.")
            return

        customer = {
            "customer_id": customer_id,
            "customer_name": customer_name,
            "phone": phone
        }
        customers.append(customer)
        print("\nCustomer registered successfully.")
    except (ValueError, TypeError) as error:
        print(f"Registration error: {error}")


# ---------- CUSTOMER UPDATE ----------

def update_customer():
    print("\n========== UPDATE CUSTOMER ==========")
    try:
        customer_id = input("Enter customer ID to update: ").strip().upper()
        customer = find_customer(customer_id)
        if customer is None:
            raise ValueError("Customer does not exist.")

        print(f"Current name : {customer['customer_name']}")
        new_name = input("Enter new name (leave blank to keep): ").strip()

        print(f"Current phone: {customer['phone']}")
        new_phone = input("Enter new phone (leave blank to keep): ").strip()

        if not new_name and not new_phone:
            print("No changes were entered. Update cancelled.")
            return

        if new_name:
            validate_name(new_name, "Customer name")
        if new_phone:
            validate_phone(new_phone)

        if not confirm(f"Update customer {customer['customer_id']}?"):
            print("Update cancelled.")
            return

        if new_name:
            customer["customer_name"] = new_name
        if new_phone:
            customer["phone"] = new_phone
        print("\nCustomer updated successfully.")
    except (ValueError, TypeError) as error:
        print(f"Update error: {error}")


# ---------- CUSTOMER DELETE ----------

def delete_customer():
    print("\n========== DELETE CUSTOMER ==========")
    try:
        customer_id = input("Enter customer ID to delete: ").strip().upper()
        customer = find_customer(customer_id)
        if customer is None:
            raise ValueError("Customer does not exist.")

        # Uses linear search to check for active rentals by this customer
        rented = linear_search_exact(vehicles, "rented_by", customer_id)
        if rented:
            raise ValueError("Cannot delete customer with rented vehicles.")

        if not confirm(
            f"Permanently delete customer '{customer['customer_name']}' "
            f"({customer['customer_id']})? This cannot be undone."
        ):
            print("Delete cancelled.")
            return

        customers.remove(customer)
        print("\nCustomer deleted successfully.")
    except (ValueError, TypeError) as error:
        print(f"Delete error: {error}")


# ---------- VEHICLE REGISTRATION ----------

def register_vehicle():
    print("\n========== VEHICLE REGISTRATION ==========")
    try:
        registration_number = input("Enter vehicle registration number: ").strip().upper()
        validate_registration(registration_number)

        if find_vehicle(registration_number) is not None:
            raise ValueError("Vehicle registration already exists.")

        vehicle_model = input("Enter vehicle model: ").strip()
        validate_model(vehicle_model)

        types_text = ", ".join(VALID_VEHICLE_TYPES)
        vehicle_type_input = input(f"Enter vehicle type ({types_text}): ").strip()
        vehicle_type = canonical_vehicle_type(vehicle_type_input)
        if vehicle_type is None:
            raise ValueError(f"Vehicle type must be one of: {types_text}.")

        if not confirm(
            f"Register '{vehicle_model}' ({registration_number}) as {vehicle_type}?"
        ):
            print("Registration cancelled.")
            return

        vehicle = {
            "registration_number": registration_number,
            "vehicle_model": vehicle_model,
            "vehicle_type": vehicle_type,
            "status": "Available",
            "rented_by": None
        }
        vehicles.append(vehicle)
        print("\nVehicle registered successfully.")
    except (ValueError, TypeError) as error:
        print(f"Registration error: {error}")


# ---------- VEHICLE UPDATE ----------

def update_vehicle():
    print("\n========== UPDATE VEHICLE ==========")
    try:
        registration_number = input("Enter vehicle registration to update: ").strip().upper()
        vehicle = find_vehicle(registration_number)
        if vehicle is None:
            raise ValueError("Vehicle does not exist.")

        print(f"Current model: {vehicle['vehicle_model']}")
        new_model = input("Enter new model (leave blank to keep): ").strip()

        print(f"Current type : {vehicle['vehicle_type']}")
        new_type_input = input("Enter new type (leave blank to keep): ").strip()

        if not new_model and not new_type_input:
            print("No changes were entered. Update cancelled.")
            return

        new_type = None
        if new_model:
            validate_model(new_model)
        if new_type_input:
            new_type = canonical_vehicle_type(new_type_input)
            if new_type is None:
                raise ValueError(
                    f"Vehicle type must be one of: {', '.join(VALID_VEHICLE_TYPES)}."
                )

        if not confirm(f"Update vehicle {vehicle['registration_number']}?"):
            print("Update cancelled.")
            return

        if new_model:
            vehicle["vehicle_model"] = new_model
        if new_type:
            vehicle["vehicle_type"] = new_type
        print("\nVehicle updated successfully.")
    except (ValueError, TypeError) as error:
        print(f"Update error: {error}")


# ---------- VEHICLE DELETE ----------

def delete_vehicle():
    print("\n========== DELETE VEHICLE ==========")
    try:
        registration_number = input("Enter vehicle registration to delete: ").strip().upper()
        vehicle = find_vehicle(registration_number)
        if vehicle is None:
            raise ValueError("Vehicle does not exist.")

        if vehicle["status"] == "Rented":
            raise ValueError("Cannot delete a rented vehicle.")

        if not confirm(
            f"Permanently delete vehicle '{vehicle['vehicle_model']}' "
            f"({vehicle['registration_number']})? This cannot be undone."
        ):
            print("Delete cancelled.")
            return

        vehicles.remove(vehicle)
        print("\nVehicle deleted successfully.")
    except (ValueError, TypeError) as error:
        print(f"Delete error: {error}")


# ---------- VEHICLE SEARCH ----------

def search_vehicle():
    print("\n========== VEHICLE SEARCH ==========")
    print("1. Search by Registration Number")
    print("2. Search by Vehicle Model")
    choice = input("Enter your choice: ").strip()

    if choice == "1":
        search_key = "registration_number"
    elif choice == "2":
        search_key = "vehicle_model"
    else:
        print("Invalid search option.")
        return

    search_value = input("Enter search value: ").strip()
    if not search_value:
        print("Search value cannot be empty.")
        return

    # Uses linear search (substring, case-insensitive)
    results = linear_search_contains(vehicles, search_key, search_value)

    if not results:
        print("\nNo matching vehicles found.")
        return

    print(f"\n{len(results)} vehicle(s) found.")
    for vehicle in results:
        print("-" * 40)
        print(f"Registration: {vehicle['registration_number']}")
        print(f"Model: {vehicle['vehicle_model']}")
        print(f"Type: {vehicle['vehicle_type']}")
        print(f"Status: {vehicle['status']}")


# ---------- SEARCH AVAILABLE VEHICLES ----------

def search_available_vehicles():
    print("\n========== AVAILABLE VEHICLES ==========")

    # Uses linear search (exact match on status = "Available")
    available = linear_search_exact(vehicles, "status", "Available")

    if not available:
        print("No vehicles are currently available.")
        return

    print(f"\n{len(available)} available vehicle(s):")
    for vehicle in available:
        print("-" * 40)
        print(f"Registration: {vehicle['registration_number']}")
        print(f"Model: {vehicle['vehicle_model']}")
        print(f"Type: {vehicle['vehicle_type']}")
        print(f"Status: {vehicle['status']}")


# ---------- VEHICLE RENTAL ----------

def rent_vehicle():
    print("\n========== RENT A VEHICLE ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        customer = find_customer(customer_id)
        if customer is None:
            raise ValueError("Customer not found. Register the customer first.")

        registration_number = input("Enter vehicle registration number: ").strip().upper()
        vehicle = find_vehicle(registration_number)
        if vehicle is None:
            raise ValueError("Vehicle not found.")
        if vehicle["status"] != "Available":
            raise ValueError("Vehicle is currently not available for rental.")

        if not confirm(
            f"Rent '{vehicle['vehicle_model']}' "
            f"({vehicle['registration_number']}) to {customer['customer_name']}?"
        ):
            print("Rental cancelled.")
            return

        vehicle["status"] = "Rented"
        vehicle["rented_by"] = customer_id

        print("\nVehicle rented successfully.")
        print(f"Customer: {customer['customer_name']}")
        print(f"Vehicle: {vehicle['vehicle_model']}")
        print(f"Registration: {vehicle['registration_number']}")
    except (ValueError, TypeError) as error:
        print(f"Rental error: {error}")


# ---------- VEHICLE RETURN ----------

def return_vehicle():
    print("\n========== RETURN A VEHICLE ==========")
    try:
        registration_number = input("Enter vehicle registration number: ").strip().upper()
        vehicle = find_vehicle(registration_number)
        if vehicle is None:
            raise ValueError("Vehicle not found.")
        if vehicle["status"] != "Rented":
            raise ValueError("This vehicle is not currently rented.")

        if not confirm(
            f"Return vehicle '{vehicle['vehicle_model']}' "
            f"({vehicle['registration_number']})?"
        ):
            print("Return cancelled.")
            return

        vehicle["status"] = "Available"
        vehicle["rented_by"] = None

        print("\nVehicle returned successfully.")
        print(f"Vehicle: {vehicle['vehicle_model']}")
        print(f"Registration: {vehicle['registration_number']}")
        print("Vehicle status: Available")
    except (ValueError, TypeError) as error:
        print(f"Return error: {error}")


# ---------- DISPLAY ALL VEHICLES ----------

def display_vehicles():
    print("\n========== VEHICLE INVENTORY ==========")
    if not vehicles:
        print("No vehicles registered.")
        return

    for vehicle in vehicles:
        print("-" * 40)
        print(f"Registration: {vehicle['registration_number']}")
        print(f"Model: {vehicle['vehicle_model']}")
        print(f"Type: {vehicle['vehicle_type']}")
        print(f"Status: {vehicle['status']}")
        if vehicle["rented_by"] is None:
            print("Rented By: None")
        else:
            print(f"Rented By: {vehicle['rented_by']}")


# ---------- MAIN MENU ----------

def main():
    while True:
        print("\n" + "=" * 50)
        print("           ABC VEHICLE RENTALS")
        print("       PROCEDURAL MANAGEMENT SYSTEM")
        print("=" * 50)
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
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                register_customer()
            elif choice == "2":
                register_vehicle()
            elif choice == "3":
                search_vehicle()
            elif choice == "4":
                search_available_vehicles()
            elif choice == "5":
                rent_vehicle()
            elif choice == "6":
                return_vehicle()
            elif choice == "7":
                display_vehicles()
            elif choice == "8":
                update_customer()
            elif choice == "9":
                delete_customer()
            elif choice == "10":
                update_vehicle()
            elif choice == "11":
                delete_vehicle()
            elif choice == "12":
                if not confirm("Are you sure you want to exit?"):
                    continue
                print("\nThank you for using ABC Vehicle Rentals.")
                print("Application closed successfully.")
                break
            else:
                print("\nInvalid menu option. Please try again.")
        except (EOFError, KeyboardInterrupt):
            print("\nApplication interrupted.")
            break
        except (TypeError, ValueError, KeyError) as error:
            print(f"\nA processing error occurred: {error}")
        except Exception as error:
            print(f"\nUnexpected error: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()