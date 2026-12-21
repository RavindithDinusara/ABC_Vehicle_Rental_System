# OOP V_Rental version — simplified using fundamentals only


class Customer:
    # Represents a vehicle rental customer.
    def __init__(self, customer_id, customer_name, phone):
        # Store the customer's personal and identification details.
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.phone = phone


class Vehicle:
    # Represents a vehicle available for rental.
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
    # Manages customers, vehicles and rental operations using OOP.
    VALID_VEHICLE_TYPES = ("Car", "SUV", "Van", "Motorcycle", "Truck")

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
            Vehicle("CAD-9012", "Suzuki Alto", "Car", "Rented", "C002")
        ]

    # ---------- HELPERS ----------
    @staticmethod
    def confirm(message):
        # Ask the user for a yes/no confirmation.
        while True:
            answer = input(f"{message} (y/n): ").strip().lower()
            if answer == "y" or answer == "yes":
                return True
            if answer == "n" or answer == "no":
                return False
            print("Please enter 'y' or 'n'.")

    @staticmethod
    def canonical_vehicle_type(value):
        # Return the canonical vehicle type, or None if invalid.
        for t in VehicleRentalSystem.VALID_VEHICLE_TYPES:
            if t.lower() == value.lower():
                return t
        return None

    @staticmethod
    def validate_customer_id(customer_id):
        if not customer_id:
            raise ValueError("Customer ID cannot be empty.")
        if len(customer_id) < 3 or len(customer_id) > 10:
            raise ValueError("Customer ID must be 3-10 characters long.")
        if not customer_id[0].isalpha():
            raise ValueError("Customer ID must start with a letter.")
        if not customer_id.isalnum():
            raise ValueError("Customer ID can only contain letters and digits.")

    @staticmethod
    def validate_name(name, label="Name"):
        if not name:
            raise ValueError(f"{label} cannot be empty.")
        if len(name) < 2 or len(name) > 50:
            raise ValueError(f"{label} must be between 2 and 50 characters.")
        for ch in name:
            if not (ch.isalpha() or ch == " " or ch == "." or ch == "'" or ch == "-"):
                raise ValueError(f"{label} contains an invalid character: {ch}")

    @staticmethod
    def validate_phone(phone):
        if len(phone) != 10:
            raise ValueError("Phone number must contain exactly 10 digits.")
        if not phone.isdigit():
            raise ValueError("Phone number must contain digits only.")
        if not phone.startswith("0"):
            raise ValueError("Phone number must start with 0.")

    @staticmethod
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

    @staticmethod
    def validate_model(model):
        if not model:
            raise ValueError("Vehicle model cannot be empty.")
        if len(model) < 2 or len(model) > 50:
            raise ValueError("Vehicle model must be between 2 and 50 characters.")
        for ch in model:
            if not (ch.isalnum() or ch == " " or ch == "-"):
                raise ValueError(f"Vehicle model contains an invalid character: {ch}")

    # ---------- LOOKUPS ----------
    def find_customer(self, customer_id):
        # Search for a customer using a case-insensitive ID comparison.
        for customer in self.customers:
            if customer.customer_id.lower() == customer_id.lower():
                return customer
        return None

    def find_vehicle(self, registration_number):
        for vehicle in self.vehicles:
            if vehicle.registration_number.lower() == registration_number.lower():
                return vehicle
        return None

    # ---------- CUSTOMER CRUD ----------
    def register_customer(self):
        # Collect, validate and register a new customer.
        try:
            customer_id = input("Enter customer ID: ").strip().upper()
            customer_name = input("Enter customer name: ").strip()
            phone = input("Enter phone number: ").strip()

            self.validate_customer_id(customer_id)
            self.validate_name(customer_name, "Customer name")
            self.validate_phone(phone)

            if self.find_customer(customer_id) is not None:
                raise ValueError("Customer ID already exists.")

            if not self.confirm(
                f"Register customer '{customer_name}' (ID: {customer_id})?"
            ):
                print("Registration cancelled.")
                return

            customer = Customer(customer_id, customer_name, phone)
            self.customers.append(customer)
            print("Customer registered successfully.")
        except (ValueError, TypeError) as error:
            print(f"Registration error: {error}")

    def update_customer(self):
        # Update an existing customer's name and/or phone.
        try:
            customer_id = input("Enter customer ID to update: ").strip().upper()
            customer = self.find_customer(customer_id)
            if customer is None:
                raise ValueError("Customer does not exist.")

            print(f"Current name : {customer.customer_name}")
            new_name = input("Enter new name (leave blank to keep): ").strip()
            print(f"Current phone: {customer.phone}")
            new_phone = input("Enter new phone (leave blank to keep): ").strip()

            if not new_name and not new_phone:
                print("No changes were entered. Update cancelled.")
                return

            if new_name:
                self.validate_name(new_name, "Customer name")
            if new_phone:
                self.validate_phone(new_phone)

            if not self.confirm(f"Update customer {customer.customer_id}?"):
                print("Update cancelled.")
                return

            if new_name:
                customer.customer_name = new_name
            if new_phone:
                customer.phone = new_phone
            print("Customer updated successfully.")
        except (ValueError, TypeError) as error:
            print(f"Update error: {error}")

    def delete_customer(self):
        # Delete a customer if they have no active rentals.
        try:
            customer_id = input("Enter customer ID to delete: ").strip().upper()
            customer = self.find_customer(customer_id)
            if customer is None:
                raise ValueError("Customer does not exist.")

            for vehicle in self.vehicles:
                if vehicle.rented_by is not None:
                    if vehicle.rented_by.lower() == customer.customer_id.lower():
                        raise ValueError("Cannot delete customer with rented vehicles.")

            if not self.confirm(
                f"Permanently delete customer '{customer.customer_name}' "
                f"({customer.customer_id})? This cannot be undone."
            ):
                print("Delete cancelled.")
                return

            self.customers.remove(customer)
            print("Customer deleted successfully.")
        except (ValueError, TypeError) as error:
            print(f"Delete error: {error}")

    # ---------- VEHICLE CRUD ----------
    def register_vehicle(self):
        # Collect, validate and register a new vehicle.
        try:
            registration = input("Enter vehicle registration no: ").strip().upper()
            model = input("Enter vehicle model: ").strip()

            types_text = ", ".join(VehicleRentalSystem.VALID_VEHICLE_TYPES)
            vehicle_type_input = input(f"Enter vehicle type ({types_text}): ").strip()

            self.validate_registration(registration)
            self.validate_model(model)

            vehicle_type = self.canonical_vehicle_type(vehicle_type_input)
            if vehicle_type is None:
                raise ValueError(f"Vehicle type must be one of: {types_text}.")

            if self.find_vehicle(registration) is not None:
                raise ValueError("Vehicle registration already exists.")

            if not self.confirm(
                f"Register '{model}' ({registration}) as {vehicle_type}?"
            ):
                print("Registration cancelled.")
                return

            vehicle = Vehicle(registration, model, vehicle_type)
            self.vehicles.append(vehicle)
            print("Vehicle registered successfully.")
        except (ValueError, TypeError) as error:
            print(f"Registration error: {error}")

    def update_vehicle(self):
        # Update an existing vehicle's model and/or type.
        try:
            registration = input("Enter vehicle registration to update: ").strip().upper()
            vehicle = self.find_vehicle(registration)
            if vehicle is None:
                raise ValueError("Vehicle does not exist.")

            print(f"Current model: {vehicle.vehicle_model}")
            new_model = input("Enter new model (leave blank to keep): ").strip()
            print(f"Current type : {vehicle.vehicle_type}")
            new_type_input = input("Enter new type (leave blank to keep): ").strip()

            if not new_model and not new_type_input:
                print("No changes were entered. Update cancelled.")
                return

            new_type = None
            if new_model:
                self.validate_model(new_model)
            if new_type_input:
                new_type = self.canonical_vehicle_type(new_type_input)
                if new_type is None:
                    types_text = ", ".join(VehicleRentalSystem.VALID_VEHICLE_TYPES)
                    raise ValueError(f"Vehicle type must be one of: {types_text}.")

            if not self.confirm(f"Update vehicle {vehicle.registration_number}?"):
                print("Update cancelled.")
                return

            if new_model:
                vehicle.vehicle_model = new_model
            if new_type:
                vehicle.vehicle_type = new_type
            print("Vehicle updated successfully.")
        except (ValueError, TypeError) as error:
            print(f"Update error: {error}")

    def delete_vehicle(self):
        # Delete a vehicle if it is not currently rented.
        try:
            registration = input("Enter vehicle registration to delete: ").strip().upper()
            vehicle = self.find_vehicle(registration)
            if vehicle is None:
                raise ValueError("Vehicle does not exist.")

            if vehicle.status == "Rented":
                raise ValueError("Cannot delete a rented vehicle.")

            if not self.confirm(
                f"Permanently delete vehicle '{vehicle.vehicle_model}' "
                f"({vehicle.registration_number})? This cannot be undone."
            ):
                print("Delete cancelled.")
                return

            self.vehicles.remove(vehicle)
            print("Vehicle deleted successfully.")
        except (ValueError, TypeError) as error:
            print(f"Delete error: {error}")

    # ---------- SEARCH ----------
    def search_vehicle(self):
        # Search for vehicles by registration number or model.
        try:
            print("\n1. Search by registration number")
            print("2. Search by vehicle model")
            choice = input("Select search option: ").strip()

            if choice != "1" and choice != "2":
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
                if search_value.lower() in field.lower():
                    matches.append(vehicle)

            if matches:
                for vehicle in matches:
                    self.display_vehicle(vehicle)
            else:
                print("No matching vehicles found.")
        except (ValueError, TypeError) as error:
            print(f"Search error: {error}")

    # ---------- SEARCH AVAILABLE VEHICLES (NEW) ----------
    def search_available_vehicles(self):
        # Display only vehicles whose status is "Available".
        print("\n========== AVAILABLE VEHICLES ==========")

        available = []
        for vehicle in self.vehicles:
            if vehicle.status == "Available":
                available.append(vehicle)

        if not available:
            print("No vehicles are currently available.")
            return

        print(f"\n{len(available)} available vehicle(s):")
        for vehicle in available:
            self.display_vehicle(vehicle)

    # ---------- RENT / RETURN ----------
    def rent_vehicle(self):
        # Assign an available vehicle to a registered customer.
        try:
            customer_id = input("Enter customer ID: ").strip().upper()
            registration = input("Enter vehicle registration: ").strip().upper()

            customer = self.find_customer(customer_id)
            vehicle = self.find_vehicle(registration)

            if customer is None:
                raise ValueError("Customer does not exist.")
            if vehicle is None:
                raise ValueError("Vehicle does not exist.")
            if vehicle.status != "Available":
                raise ValueError(
                    f"Vehicle is currently {vehicle.status.lower()} and cannot be rented."
                )

            if not self.confirm(
                f"Rent '{vehicle.vehicle_model}' ({vehicle.registration_number}) "
                f"to {customer.customer_name}?"
            ):
                print("Rental cancelled.")
                return

            vehicle.rent(customer.customer_id)
            print("Vehicle rented successfully.")
        except (ValueError, TypeError) as error:
            print(f"Rental error: {error}")

    def return_vehicle(self):
        # Process the return of a rented vehicle.
        try:
            registration = input("Enter vehicle registration: ").strip().upper()

            vehicle = self.find_vehicle(registration)
            if vehicle is None:
                raise ValueError("Vehicle does not exist.")
            if vehicle.status != "Rented":
                raise ValueError("Vehicle is not currently rented.")

            if not self.confirm(
                f"Return vehicle '{vehicle.vehicle_model}' "
                f"({vehicle.registration_number})?"
            ):
                print("Return cancelled.")
                return

            vehicle.return_vehicle()
            print("Vehicle returned successfully.")
        except (ValueError, TypeError) as error:
            print(f"Return error: {error}")

    # ---------- DISPLAY ----------
    @staticmethod
    def display_vehicle(vehicle):
        # Display the details of a single vehicle object.
        print("\nRegistration:", vehicle.registration_number)
        print("Model:", vehicle.vehicle_model)
        print("Type:", vehicle.vehicle_type)
        print("Status:", vehicle.status)
        if vehicle.rented_by is None:
            print("Rented by: None")
        else:
            print(f"Rented by: {vehicle.rented_by}")

    def display_vehicles(self):
        # Display all registered vehicles.
        if not self.vehicles:
            print("No vehicles registered.")
            return

        for vehicle in self.vehicles:
            self.display_vehicle(vehicle)

    # ---------- MENU ----------
    def run(self):
        # Run the main menu and handle user selections.
        while True:
            try:
                print("\n===== ABC VEHICLE RENTAL SYSTEM (OOP) =====")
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

                choice = input("Enter your choice: ").strip()
                if choice == "1":
                    self.register_customer()
                elif choice == "2":
                    self.register_vehicle()
                elif choice == "3":
                    self.search_vehicle()
                elif choice == "4":
                    self.search_available_vehicles()
                elif choice == "5":
                    self.rent_vehicle()
                elif choice == "6":
                    self.return_vehicle()
                elif choice == "7":
                    self.display_vehicles()
                elif choice == "8":
                    self.update_customer()
                elif choice == "9":
                    self.delete_customer()
                elif choice == "10":
                    self.update_vehicle()
                elif choice == "11":
                    self.delete_vehicle()
                elif choice == "12":
                    if not self.confirm("Are you sure you want to exit?"):
                        continue
                    print("Thank you for using ABC Vehicle Rental System.")
                    break
                else:
                    print("Invalid choice. Please select 1-12.")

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