# Object-Oriented Programming Implementation

# LINEAR SEARCH
def linear_search(records, attribute, value):
    for record in records:
        if getattr(record, attribute).lower() == value.lower():
            return record
    return None

# CUSTOMER CLASS
class Customer:
    def __init__(self, customer_id, name, phone):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone

# VEHICLE CLASS
class Vehicle:
    def __init__(self, registration, model, vehicle_type):
        self.registration = registration
        self.model = model
        self.vehicle_type = vehicle_type
        self.status = "Available"

# RENTAL CLASS
class Rental:
    def __init__(self, rental_id, customer, vehicle):
        self.rental_id = rental_id
        self.customer = customer
        self.vehicle = vehicle
        self.status = "Active"

# VEHICLE RENTAL SYSTEM CLASS
class VehicleRentalSystem:
    def __init__(self):
        self.customers = []
        self.vehicles = []
        self.rentals = []
        self.load_sample_data()

    # LOAD SAMPLE DATA
    def load_sample_data(self):
        customer1 = Customer("C001", "Kamal Perera", "0771234567")
        customer2 = Customer("C002", "Nimal Silva", "0712345678")
        self.customers.extend([customer1, customer2])

        vehicle1 = Vehicle("CAB-1234", "Toyota Axio", "Car")
        vehicle2 = Vehicle("VAN-5678", "Nissan Caravan", "Van")
        vehicle3 = Vehicle("SUV-9012", "Toyota RAV4", "SUV")
        vehicle4 = Vehicle("CAR-3456", "Honda Civic", "Car")
        self.vehicles.extend([vehicle1, vehicle2, vehicle3, vehicle4])
        vehicle1.status = "Rented"

        rental1 = Rental("R1", customer1, vehicle1)
        self.rentals.append(rental1)

    # REGISTER CUSTOMER
    def register_customer(self):
        customer_id = input("Enter customer ID: ").strip()
        if linear_search(self.customers, "customer_id", customer_id):
            print("Customer ID already exists.")
            return

        name = input("Enter customer name: ").strip()
        phone = input("Enter phone number: ").strip()

        if not customer_id or not name or not phone:
            print("Please enter all customer details.")
            return
        customer = Customer(customer_id, name, phone)
        self.customers.append(customer)
        print("Customer registered successfully.")

    # REGISTER VEHICLE
    def register_vehicle(self):
        registration = input("Enter vehicle registration: ").strip()

        if linear_search(self.vehicles, "registration", registration):
            print("Vehicle already exists.")
            return

        model = input("Enter vehicle model: ").strip()
        vehicle_type = input("Enter vehicle type: ").strip()

        if not registration or not model or not vehicle_type:
            print("Please enter all vehicle details.")
            return
        vehicle = Vehicle(registration, model, vehicle_type)
        self.vehicles.append(vehicle)
        print("Vehicle registered successfully.")

    # SEARCH AVAILABLE VEHICLES
    def search_available_vehicles(self):
        search_value = input("Enter vehicle model or registration: ").strip().lower()

        if not search_value:
            print("Please enter a search value.")
            return
        found = False

        for vehicle in self.vehicles:
            if vehicle.status == "Available":
                if (search_value in vehicle.model.lower()
                        or search_value in vehicle.registration.lower()):
                    print("Registration:", vehicle.registration,"| Model:", vehicle.model,"| Type:", vehicle.vehicle_type)
                    found = True
        if not found:
            print("No available vehicles found.")

    # RENT VEHICLE
    def rent_vehicle(self):
        customer_id = input("Enter customer ID: ").strip()

        customer = linear_search(self.customers, "customer_id", customer_id)
        if customer is None:
            print("Customer not found.")
            return
        registration = input("Enter vehicle registration: ").strip()

        vehicle = linear_search(self.vehicles, "registration", registration)
        if vehicle is None:
            print("Vehicle not found.")
            return
        if vehicle.status != "Available":
            print("Vehicle is not available.")
            return

        rental_id = "R" + str(len(self.rentals) + 1)

        rental = Rental(rental_id, customer, vehicle)
        self.rentals.append(rental)

        vehicle.status = "Rented"
        print("Vehicle rented successfully.")
        print("Rental ID:", rental_id)

    # RETURN VEHICLE
    def return_vehicle(self):
        rental_id = input("Enter rental ID: ").strip()
        rental = linear_search(self.rentals, "rental_id", rental_id)
        if rental is None or rental.status != "Active":
            print("Active rental not found.")
            return
        rental.vehicle.status = "Available"
        rental.status = "Returned"
        print("Vehicle returned successfully.")

    # VIEW RENTAL RECORDS
    def view_rentals(self):
        if not self.rentals:
            print("No rental records available.")
            return

        for rental in self.rentals:
            print("Rental ID:", rental.rental_id,"| Customer:", rental.customer.name,"| Vehicle:", rental.vehicle.registration,"| Status:", rental.status)

    # MAIN MENU
    def run(self):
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
                self.register_customer()
            elif choice == "2":
                self.register_vehicle()
            elif choice == "3":
                self.search_available_vehicles()
            elif choice == "4":
                self.rent_vehicle()
            elif choice == "5":
                self.return_vehicle()
            elif choice == "6":
                self.view_rentals()
            elif choice == "0":
                print("Thank you for using the system.")
                break
            else:
                print("Invalid choice. Please try again.")

# START PROGRAM
if __name__ == "__main__":
    system = VehicleRentalSystem()
    system.run()