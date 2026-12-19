#OOP V_Reantal version
class Customer:
    #Represents a vehicle rental customer.
    def __init__(self, customer_id, customer_name, phone):
        # Store the customer's personal and identification details.
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.phone = phone

class Vehicle:
    #Represents a vehicle available for rental.
    def __init__(self, registration_number, vehicle_model,
                 vehicle_type, status="Available", rented_by=None):

        # Initialise the vehicle's details and current rental status.
        self.registration_number = registration_number
        self.vehicle_model = vehicle_model
        self.vehicle_type = vehicle_type
        self.status = status
        self.rented_by = rented_by

    def rent(self, customer_id):
        if self.status != "Available":
            raise ValueError("Vehicle is already rented.")
        self.status = "Rented"
        self.rented_by = customer_id

    def return_vehicle(self):
        if self.status != "Rented":
            raise ValueError("Vehicle is not currently rented.")
        self.status = "Available"
        self.rented_by = None

class VehicleRentalSystem:
    #Manages customers, vehicles and rental operations using OOP.
    def __init__(self):
        # Create an initial collection of customer objects.
        self.customers = [
            Customer("C001", "Kamal Perera", "0771234567"),
            Customer("C002", "Nimal Silva", "0712345678")
        ]
        # Create sample vehicle objects with their initial rental statuses.
        self.vehicles = [
            Vehicle("CAB-1234", "Toyota Axio", "Car"),
            Vehicle("CBB-5678", "Honda Vezel", "SUV"),
            Vehicle("CAD-9012", "Suzuki Alto", "Car","Rented", "C002")
        ]

    def find_customer(self, customer_id):
        # Search for a customer using a case-insensitive ID comparison.
        for customer in self.customers:
            if customer.customer_id.casefold() == customer_id.casefold():
                return customer
        return None

    def find_vehicle(self, registration_number):
        for vehicle in self.vehicles:
            if vehicle.registration_number.casefold() == registration_number.casefold():
                return vehicle
        return None

    def register_customer(self):
        #Collect, validate and register a new customer.
        try:
            customer_id = input("Enter customer ID: ").strip()
            customer_name = input("Enter customer name: ").strip()
            phone = input("Enter phone number: ").strip()

            if not customer_id or not customer_name:
                raise ValueError("Customer ID and name cannot be empty.")
            if self.find_customer(customer_id):
                raise ValueError("Customer ID already exists.")
            if not phone.isdigit() or len(phone) != 10:
                raise ValueError("Phone number must contain exactly 10 digits.")

            customer = Customer(customer_id, customer_name, phone)
            self.customers.append(customer)
            print("Customer registered successfully.")
        except (ValueError, TypeError) as error:
            print(f"Registration error: {error}")

    def register_vehicle(self):
        #Collect, validate and register a new vehicle.
        try:
            registration = input("Enter vehicle registration no: ").strip()
            model = input("Enter vehicle model: ").strip()
            vehicle_type = input("Enter vehicle type: ").strip()

            if not registration or not model or not vehicle_type:
                raise ValueError("All vehicle details are required.")
            if self.find_vehicle(registration):
                raise ValueError("Vehicle registration already exists.")
            vehicle = Vehicle(registration, model, vehicle_type)
            self.vehicles.append(vehicle)
            print("Vehicle registered successfully.")
        except (ValueError, TypeError) as error:
            print(f"Registration error: {error}")

    def search_vehicle(self):
        #Search for vehicles by registration number or model.
        try:
            print("\n1. Search by registration number")
            print("2. Search by vehicle model")
            choice = input("Select search option: ").strip()
            if choice not in ("1", "2"):
                raise ValueError("Invalid search option.")

            search_value = input("Enter search value: ").strip()
            if not search_value:
                raise ValueError("Search value cannot be empty.")

            # Store all vehicles that match the search criteria.
            matches = []
            for vehicle in self.vehicles:
                if choice == "1":
                    field = vehicle.registration_number
                else:
                    field = vehicle.vehicle_model
                if search_value.casefold() in field.casefold():
                    matches.append(vehicle)
            if matches:
                for vehicle in matches:
                    self.display_vehicle(vehicle)
            else:
                print("No matching vehicles found.")
        except (ValueError, TypeError) as error:
            print(f"Search error: {error}")

    def rent_vehicle(self):
        #Assign an available vehicle to a registered customer.

        try:
            customer_id = input("Enter customer ID: ").strip()
            registration = input("Enter vehicle registration: ").strip()

            customer = self.find_customer(customer_id)
            vehicle = self.find_vehicle(registration)

            if customer is None:
                raise ValueError("Customer does not exist.")
            if vehicle is None:
                raise ValueError("Vehicle does not exist.")
            vehicle.rent(customer.customer_id)
            print("Vehicle rented successfully.")
        except (ValueError, TypeError) as error:
            print(f"Rental error: {error}")

    def return_vehicle(self):
        #Process the return of a rented vehicle.
        try:
            registration = input("Enter vehicle registration: ").strip()

            vehicle = self.find_vehicle(registration)
            if vehicle is None:
                raise ValueError("Vehicle does not exist.")

            vehicle.return_vehicle()

            print("Vehicle returned successfully.")
        except (ValueError, TypeError) as error:
            print(f"Return error: {error}")

    @staticmethod
    def display_vehicle(vehicle):
        #Display the details of a single vehicle object.

        print("\nRegistration:", vehicle.registration_number)
        print("Model:", vehicle.vehicle_model)
        print("Type:", vehicle.vehicle_type)
        print("Status:", vehicle.status)
        print("Rented by:", vehicle.rented_by or "None")

    def display_vehicles(self):
        #Display all registered vehicles.
        if not self.vehicles:
            print("No vehicles registered.")
            return

        for vehicle in self.vehicles:
            self.display_vehicle(vehicle)

    def run(self):
        #Run the main menu and handle user selections
        # Continue displaying the menu until the user chooses to exit.
        while True:
            try:
                print("\n===== ABC VEHICLE RENTAL SYSTEM (OOP) =====")
                print("1. Register Customer")
                print("2. Register Vehicle")
                print("3. Search Vehicle")
                print("4. Rent Vehicle")
                print("5. Return Vehicle")
                print("6. Display All Vehicles")
                print("7. Exit")

                choice = input("Enter your choice: ").strip()
                if choice == "1":
                    self.register_customer()
                elif choice == "2":
                    self.register_vehicle()
                elif choice == "3":
                    self.search_vehicle()
                elif choice == "4":
                    self.rent_vehicle()
                elif choice == "5":
                    self.return_vehicle()
                elif choice == "6":
                    self.display_vehicles()
                elif choice == "7":
                    print("Thank you for using ABC Vehicle Rental System.")
                    break
                else:
                    print("Invalid choice. Please select 1-7.")

            except (EOFError, KeyboardInterrupt):
                print("\nProgram interrupted. Exiting safely.")
                break
            except Exception as error:
                print(f"Unexpected error: {error}")

# Application entry point.
if __name__ == "__main__":
    try:
        system = VehicleRentalSystem()
        system.run()
    except Exception as error:
        print(f"Application could not start: {error}")