# Procedural Programming Implementation
customers = []
vehicles = []
rentals = []

# SAMPLE DATA
def load_sample_data():
    customers.extend([
        {"id": "C001","name": "Kamal Perera","phone": "0771234567"},
        {"id": "C002","name": "Nimal Silva","phone": "0712345678"}
    ])

    vehicles.extend([
        {"registration": "CAB-1234","model": "Toyota Axio","type": "Car","status": "Rented"},
        {"registration": "VAN-5678","model": "Nissan Caravan","type": "Van","status": "Available"},
        {"registration": "SUV-9012","model": "Toyota RAV4","type": "SUV","status": "Available"},
        {"registration": "CAR-3456","model": "Honda Civic","type": "Car","status": "Available"}
    ])
    rentals.append({"rental_id": "R1","customer_id": "C001","registration": "CAB-1234","status": "Active"})

# LINEAR SEARCH
def linear_search(records, key, value):
    for record in records:
        if record[key].lower() == value.lower():
            return record
    return None
# CUSTOMER REGISTRATION
def register_customer():
    customer_id = input("Enter customer ID: ").strip()

    if linear_search(customers, "id", customer_id):
        print("Customer ID already exists.")
        return

    name = input("Enter customer name: ").strip()
    phone = input("Enter phone number: ").strip()

    if not customer_id or not name or not phone:
        print("Please enter all customer details.")
        return

    customers.append({"id": customer_id,"name": name,"phone": phone})
    print("Customer registered successfully.")

# VEHICLE REGISTRATION
def register_vehicle():
    registration = input("Enter vehicle registration: ").strip()

    if linear_search(vehicles, "registration", registration):
        print("Vehicle already exists.")
        return

    model = input("Enter vehicle model: ").strip()
    vehicle_type = input("Enter vehicle type: ").strip()

    if not registration or not model or not vehicle_type:
        print("Please enter all vehicle details.")
        return

    vehicles.append({"registration": registration,"model": model,"type": vehicle_type,"status": "Available"})
    print("Vehicle registered successfully.")

# SEARCH AVAILABLE VEHICLES
def search_available_vehicles():
    search_value = input("Enter vehicle model or registration: ").strip().lower()

    if not search_value:
        print("Please enter a search value.")
        return
    found = False

    for vehicle in vehicles:
        if vehicle["status"] == "Available":
            if (search_value in vehicle["model"].lower()
                    or search_value in vehicle["registration"].lower()):

                print("Registration:", vehicle["registration"],"| Model:", vehicle["model"],"| Type:", vehicle["type"])
                found = True
    if not found:
        print("No available vehicles found.")

# RENT A VEHICLE
def rent_vehicle():
    customer_id = input("Enter customer ID: ").strip()
    customer = linear_search(customers, "id", customer_id)

    if customer is None:
        print("Customer not found.")
        return

    registration = input("Enter vehicle registration: ").strip()
    vehicle = linear_search(vehicles, "registration", registration)

    if vehicle is None:
        print("Vehicle not found.")
        return
    if vehicle["status"] != "Available":
        print("Vehicle is not available.")
        return

    rental_id = "R" + str(len(rentals) + 1)
    vehicle["status"] = "Rented"
    rentals.append({"rental_id": rental_id,"customer_id": customer_id,"registration": registration,"status": "Active"})

    print("Vehicle rented successfully.")
    print("Rental ID:", rental_id)

# RETURN A VEHICLE
def return_vehicle():
    rental_id = input("Enter rental ID: ").strip()
    rental = linear_search(rentals, "rental_id", rental_id)

    if rental is None or rental["status"] != "Active":
        print("Active rental not found.")
        return

    vehicle = linear_search(vehicles, "registration", rental["registration"])

    if vehicle:
        vehicle["status"] = "Available"
    rental["status"] = "Returned"
    print("Vehicle returned successfully.")

# VIEW RENTAL RECORDS
def view_rentals():
    if not rentals:
        print("No rental records available.")
        return
    for rental in rentals:
        print("Rental ID:", rental["rental_id"],"| Customer ID:", rental["customer_id"],"| Vehicle:", rental["registration"],"| Status:", rental["status"])

# MAIN MENU
def main():
    load_sample_data()
    while True:
        print("\nABC VEHICLE RENTAL SYSTEM")
        print("1. Register Customer")
        print("2. Register Vehicle")
        print("3. Search Available Vehicles")
        print("4. Rent Vehicle")
        print("5. Return Vehicle")
        print("6. View Rental Records")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            register_customer()
        elif choice == "2":
            register_vehicle()
        elif choice == "3":
            search_available_vehicles()
        elif choice == "4":
            rent_vehicle()
        elif choice == "5":
            return_vehicle()
        elif choice == "6":
            view_rentals()
        elif choice == "0":
            print("Thank you for using the system.")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()