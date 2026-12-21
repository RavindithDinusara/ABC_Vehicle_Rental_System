#Procedural V_Reantal version
import re

# GLOBAL DATA
customers = [
    {"customer_id": "C001","customer_name": "Kamal Perera","phone": "0771234567"},
    {"customer_id": "C002","customer_name": "Nimal Silva","phone": "0712345678"}
]

vehicles = [
    {"registration_number": "CAB-1234","vehicle_model": "Toyota Axio","vehicle_type": "Car","status": "Available","rented_by": None},
    {"registration_number": "CBB-5678","vehicle_model": "Honda Vezel","vehicle_type": "SUV","status": "Available","rented_by": None},
    {"registration_number": "CAD-9012","vehicle_model": "Suzuki Alto","vehicle_type": "Car","status": "Rented","rented_by": "C002"}
]

VALID_VEHICLE_TYPES = ("Car", "SUV", "Van", "Motorcycle", "Truck")
CUSTOMER_ID_PATTERN = re.compile(r"^[A-Z][A-Z0-9]{2,9}$")
NAME_PATTERN = re.compile(r"^[A-Za-z\s.'-]+$")
MODEL_PATTERN = re.compile(r"^[A-Za-z0-9\s\-]+$")
REGISTRATION_PATTERN = re.compile(r"^[A-Z]{2,4}-\d{3,5}$")

# ---------- HELPERS ----------
def confirm(message):
    #Ask the user for a yes/no confirmation.
    while True:
        answer = input(f"{message} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")

def canonical_vehicle_type(value):
    #Return the canonical vehicle type, or None if invalid.
    for t in VALID_VEHICLE_TYPES:
        if t.lower() == value.lower():
            return t
    return None

def validate_customer_id(customer_id):
    if not customer_id:
        raise ValueError("Customer ID cannot be empty.")
    if not CUSTOMER_ID_PATTERN.match(customer_id):
        raise ValueError(
            "Customer ID must start with a letter and be 3-10 alphanumeric characters (e.g., C001)."
        )

def validate_name(name, label="Name"):
    if not name:
        raise ValueError(f"{label} cannot be empty.")
    if not NAME_PATTERN.match(name):
        raise ValueError(
            f"{label} can only contain letters, spaces, periods, apostrophes, and hyphens."
        )
    if len(name) < 2 or len(name) > 50:
        raise ValueError(f"{label} must be between 2 and 50 characters.")

def validate_phone(phone):
    if not phone.isdigit() or len(phone) != 10:
        raise ValueError("Phone number must contain exactly 10 digits.")
    if not phone.startswith("0"):
        raise ValueError("Phone number must start with 0.")

def validate_registration(registration):
    if not registration:
        raise ValueError("Vehicle registration cannot be empty.")
    if not REGISTRATION_PATTERN.match(registration):
        raise ValueError(
            "Registration must be 2-4 letters, a hyphen, and 3-5 digits (e.g., CAB-1234)."
        )

def validate_model(model):
    if not model:
        raise ValueError("Vehicle model cannot be empty.")
    if not MODEL_PATTERN.match(model):
        raise ValueError(
            "Vehicle model can only contain letters, numbers, spaces, and hyphens."
        )
    if len(model) < 2 or len(model) > 50:
        raise ValueError("Vehicle model must be between 2 and 50 characters.")

# ---------- CUSTOMER REGISTRATION ----------
def register_customer():
    #Register a new customer
    print("\n========== CUSTOMER REGISTRATION ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        validate_customer_id(customer_id)
        if any(c["customer_id"] == customer_id for c in customers):
            raise ValueError("Customer ID already exists.")

        customer_name = input("Enter customer name: ").strip()
        validate_name(customer_name, "Customer name")

        phone = input("Enter phone number: ").strip()
        validate_phone(phone)

        if not confirm(
            f"Register customer '{customer_name}' (ID: {customer_id})?"
        ):
            print("Registration cancelled.")
            return

        customer = {"customer_id": customer_id,
                    "customer_name": customer_name,
                    "phone": phone}
        customers.append(customer)
        print("\nCustomer registered successfully.")
    except (ValueError, TypeError) as error:
        print(f"Registration error: {error}")

# ---------- CUSTOMER UPDATE ----------
def update_customer():
    #Update an existing customer's name and/or phone.
    print("\n========== UPDATE CUSTOMER ==========")
    try:
        customer_id = input("Enter customer ID to update: ").strip().upper()
        customer = next(
            (c for c in customers if c["customer_id"] == customer_id), None
        )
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
    #Delete a customer if they have no active rentals.
    print("\n========== DELETE CUSTOMER ==========")
    try:
        customer_id = input("Enter customer ID to delete: ").strip().upper()
        customer = next(
            (c for c in customers if c["customer_id"] == customer_id), None
        )
        if customer is None:
            raise ValueError("Customer does not exist.")

        for vehicle in vehicles:
            if vehicle["rented_by"] == customer_id:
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
    #Register a new vehicle.
    print("\n========== VEHICLE REGISTRATION ==========")
    try:
        registration_number = input("Enter vehicle registration number: ").strip().upper()
        validate_registration(registration_number)
        if any(v["registration_number"] == registration_number for v in vehicles):
            raise ValueError("Vehicle registration already exists.")

        vehicle_model = input("Enter vehicle model: ").strip()
        validate_model(vehicle_model)

        vehicle_type_input = input(
            f"Enter vehicle type {VALID_VEHICLE_TYPES}: "
        ).strip()
        vehicle_type = canonical_vehicle_type(vehicle_type_input)
        if vehicle_type is None:
            raise ValueError(
                f"Vehicle type must be one of: {', '.join(VALID_VEHICLE_TYPES)}."
            )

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
    #Update an existing vehicle's model and/or type.
    print("\n========== UPDATE VEHICLE ==========")
    try:
        registration_number = input("Enter vehicle registration to update: ").strip().upper()
        vehicle = next(
            (v for v in vehicles if v["registration_number"] == registration_number), None
        )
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
    #Delete a vehicle if it is not currently rented.
    print("\n========== DELETE VEHICLE ==========")
    try:
        registration_number = input("Enter vehicle registration to delete: ").strip().upper()
        vehicle = next(
            (v for v in vehicles if v["registration_number"] == registration_number), None
        )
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
    #Search vehicles by registration number or model.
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
    search_value = input("Enter search value: ").strip().casefold()
    if not search_value:
        print("Search value cannot be empty.")
        return
    results = [
        vehicle for vehicle in vehicles
        if search_value in str(
            vehicle.get(search_key, "")
        ).casefold()
    ]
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

# ---------- VEHICLE RENTAL ----------
def rent_vehicle():
    #Rent an available vehicle to a registered customer.
    print("\n========== RENT A VEHICLE ==========")
    try:
        customer_id = input("Enter customer ID: ").strip().upper()
        customer = next(
            (c for c in customers if c["customer_id"] == customer_id), None
        )
        if customer is None:
            raise ValueError("Customer not found. Register the customer first.")

        registration_number = input("Enter vehicle registration number: ").strip().upper()
        vehicle = next(
            (v for v in vehicles if v["registration_number"] == registration_number), None
        )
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
    #Process the return of a rented vehicle.
    print("\n========== RETURN A VEHICLE ==========")
    try:
        registration_number = input("Enter vehicle registration number: ").strip().upper()
        vehicle = next(
            (v for v in vehicles if v["registration_number"] == registration_number), None
        )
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
    #Display all registered vehicles.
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
        print(f"Rented By: {vehicle['rented_by'] or 'None'}")

# ---------- MAIN MENU ----------
def main():
    #Display the main menu and control the application.
    while True:
        print("\n" + "=" * 50)
        print("           ABC VEHICLE RENTALS")
        print("       PROCEDURAL MANAGEMENT SYSTEM")
        print("=" * 50)
        print("1. Register Customer")
        print("2. Register Vehicle")
        print("3. Search Vehicle")
        print("4. Rent Vehicle")
        print("5. Return Vehicle")
        print("6. Display All Vehicles")
        print("7. Update Customer")
        print("8. Delete Customer")
        print("9. Update Vehicle")
        print("10. Delete Vehicle")
        print("11. Exit")
        try:
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                register_customer()
            elif choice == "2":
                register_vehicle()
            elif choice == "3":
                search_vehicle()
            elif choice == "4":
                rent_vehicle()
            elif choice == "5":
                return_vehicle()
            elif choice == "6":
                display_vehicles()
            elif choice == "7":
                update_customer()
            elif choice == "8":
                delete_customer()
            elif choice == "9":
                update_vehicle()
            elif choice == "10":
                delete_vehicle()
            elif choice == "11":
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
            print(f"\nUnexpected error: "f"{type(error).__name__}: {error}")
# APPLICATION ENTRY POINT
if __name__ == "__main__":
    main()