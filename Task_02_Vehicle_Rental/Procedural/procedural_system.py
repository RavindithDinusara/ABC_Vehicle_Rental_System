#Procedural V_Reantal version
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

# CUSTOMER REGISTRATION
def register_customer():
    #Register a new customer
    print("\n========== CUSTOMER REGISTRATION ==========")
    customer_id = input("Enter customer ID: ").strip().upper()
    if not customer_id:
        print("Customer ID cannot be empty.")
        return
    if any(c["customer_id"] == customer_id for c in customers):
        print("Customer ID already exists.")
        return
    customer_name = input("Enter customer name: ").strip()
    if not customer_name:
        print("Customer name cannot be empty.")
        return
    phone = input("Enter phone number: ").strip()
    if not phone.isdigit() or len(phone) != 10:
        print("Enter a valid 10-digit phone number.")
        return
    customer = {"customer_id": customer_id,"customer_name": customer_name,"phone": phone}
    customers.append(customer)
    print("\nCustomer registered successfully.")

# VEHICLE REGISTRATION
def register_vehicle():
    #Register a new vehicle.
    print("\n========== VEHICLE REGISTRATION ==========")
    registration_number = input("Enter vehicle registration number: ").strip().upper()
    if not registration_number:
        print("Registration number cannot be empty.")
        return
    if any(v["registration_number"] == registration_number for v in vehicles):
        print("Vehicle registration already exists.")
        return
    vehicle_model = input("Enter vehicle model: ").strip()
    if not vehicle_model:
        print("Vehicle model cannot be empty.")
        return
    vehicle_type = input("Enter vehicle type: ").strip()
    if not vehicle_type:
        print("Vehicle type cannot be empty.")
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

# VEHICLE SEARCH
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

# VEHICLE RENTAL
def rent_vehicle():
    #Rent an available vehicle to a registered customer.
    print("\n========== RENT A VEHICLE ==========")
    customer_id = input("Enter customer ID: ").strip().upper()
    customer = next((c for c in customers if c["customer_id"] == customer_id),None)
    if customer is None:
        print("Customer not found. Register the customer first.")
        return
    registration_number = input("Enter vehicle registration number: ").strip().upper()
    vehicle = next((v for v in vehicles if v["registration_number"] == registration_number),None)
    if vehicle is None:
        print("Vehicle not found.")
        return
    if vehicle["status"] != "Available":
        print("Vehicle is currently not available for rental.")
        return
    vehicle["status"] = "Rented"
    vehicle["rented_by"] = customer_id

    print("\nVehicle rented successfully.")
    print(f"Customer: {customer['customer_name']}")
    print(f"Vehicle: {vehicle['vehicle_model']}")
    print(f"Registration: {vehicle['registration_number']}")

# VEHICLE RETURN
def return_vehicle():
    #Process the return of a rented vehicle.
    print("\n========== RETURN A VEHICLE ==========")
    registration_number = input("Enter vehicle registration number: ").strip().upper()
    vehicle = next((v for v in vehicles if v["registration_number"] == registration_number),None)
    if vehicle is None:
        print("Vehicle not found.")
        return
    if vehicle["status"] != "Rented":
        print("This vehicle is not currently rented.")
        return
    vehicle["status"] = "Available"
    vehicle["rented_by"] = None

    print("\nVehicle returned successfully.")
    print(f"Vehicle: {vehicle['vehicle_model']}")
    print(f"Registration: {vehicle['registration_number']}")
    print("Vehicle status: Available")

# DISPLAY ALL VEHICLES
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

# MAIN MENU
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
        print("7. Exit")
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