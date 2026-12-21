# ABC VEHICLE RENTAL SYSTEM
# Object-Oriented Programming (OOP) Version


# =========================================================
# LINEAR SEARCH FUNCTIONS
# =========================================================

def linear_search_exact(data, search_key, search_value):
    """Find records matching a field exactly (case-insensitive)."""

    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()

    if not target:
        return []

    results = []

    for record in data:
        try:
            if isinstance(record, dict):
                value = record.get(search_key, "")
            else:
                value = getattr(record, search_key, "")

            if str(value).strip().casefold() == target:
                results.append(record)

        except (AttributeError, TypeError):
            continue

    return results


def linear_search_contains(data, search_key, search_value):
    """Find records where a field contains the search value."""

    if not search_key or search_value is None:
        return []

    target = str(search_value).strip().casefold()

    if not target:
        return []

    results = []

    for record in data:
        try:
            if isinstance(record, dict):
                value = record.get(search_key, "")
            else:
                value = getattr(record, search_key, "")

            if target in str(value).strip().casefold():
                results.append(record)

        except (AttributeError, TypeError):
            continue

    return results


# =========================================================
# CUSTOMER CLASS
# =========================================================

class Customer:

    def __init__(self, customer_id, customer_name, phone):
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.phone = phone

    def display(self):
        print(
            f"{self.customer_id:<12}"
            f"{self.customer_name:<25}"
            f"{self.phone:<15}"
        )


# =========================================================
# VEHICLE CLASS
# =========================================================

class Vehicle:

    def __init__(
        self,
        registration_number,
        vehicle_model,
        vehicle_type,
        status="Available",
        rented_by=None
    ):
        self.registration_number = registration_number
        self.vehicle_model = vehicle_model
        self.vehicle_type = vehicle_type
        self.status = status
        self.rented_by = rented_by

    def rent(self, customer_id):

        if self.status != "Available":
            return False

        self.status = "Rented"
        self.rented_by = customer_id

        return True

    def return_vehicle(self):

        if self.status != "Rented":
            return False

        self.status = "Available"
        self.rented_by = None

        return True

    def display(self):
        print(
            f"{self.registration_number:<18}"
            f"{self.vehicle_model:<20}"
            f"{self.vehicle_type:<15}"
            f"{self.status:<15}"
            f"{self.rented_by or 'N/A':<15}"
        )


# =========================================================
# VEHICLE RENTAL SYSTEM CLASS
# =========================================================

class VehicleRentalSystem:

    VALID_VEHICLE_TYPES = (
        "Car",
        "SUV",
        "Van",
        "Motorcycle",
        "Truck"
    )

    def __init__(self):

        self.customers = [
            Customer("C001", "Kamal Perera", "0771234567"),
            Customer("C002", "Nimal Silva", "0712345678")
        ]

        self.vehicles = [
            Vehicle("CAB-1234", "Toyota Axio", "Car"),
            Vehicle("CBB-5678", "Honda Vezel", "SUV"),
            Vehicle(
                "CAD-9012",
                "Suzuki Alto",
                "Car",
                "Rented",
                "C002"
            )
        ]

    # =====================================================
    # VALIDATION METHODS
    # =====================================================

    @staticmethod
    def validate_customer_id(customer_id):

        if not isinstance(customer_id, str):
            return False

        customer_id = customer_id.strip()

        return (
            customer_id.startswith("C")
            and len(customer_id) == 4
            and customer_id[1:].isdigit()
        )

    @staticmethod
    def validate_name(name):

        if not isinstance(name, str):
            return False

        name = name.strip()

        return (
            len(name) >= 2
            and all(char.isalpha() or char.isspace()
                    for char in name)
        )

    @staticmethod
    def validate_phone(phone):

        if not isinstance(phone, str):
            return False

        phone = phone.strip()

        return (
            len(phone) == 10
            and phone.isdigit()
            and phone.startswith("0")
        )

    @staticmethod
    def validate_registration(registration):

        if not isinstance(registration, str):
            return False

        registration = registration.strip()

        return (
            len(registration) >= 5
            and registration.replace("-", "").isalnum()
        )

    @staticmethod
    def validate_model(model):

        if not isinstance(model, str):
            return False

        return len(model.strip()) >= 2

    @classmethod
    def canonical_vehicle_type(cls, vehicle_type):

        if not isinstance(vehicle_type, str):
            return None

        vehicle_type = vehicle_type.strip().casefold()

        for valid_type in cls.VALID_VEHICLE_TYPES:

            if vehicle_type == valid_type.casefold():
                return valid_type

        return None

    # =====================================================
    # CUSTOMER SEARCH
    # =====================================================

    def find_customer(self, customer_id):

        results = linear_search_exact(
            self.customers,
            "customer_id",
            customer_id
        )

        return results[0] if results else None

    # =====================================================
    # VEHICLE SEARCH
    # =====================================================

    def find_vehicle(self, registration_number):

        results = linear_search_exact(
            self.vehicles,
            "registration_number",
            registration_number
        )

        return results[0] if results else None

    # =====================================================
    # CUSTOMER MANAGEMENT
    # =====================================================

    def register_customer(self):

        print("\n--- Register Customer ---")

        customer_id = input("Enter Customer ID: ").strip().upper()

        if not self.validate_customer_id(customer_id):
            print("Invalid customer ID.")
            return

        if self.find_customer(customer_id):
            print("Customer ID already exists.")
            return

        customer_name = input("Enter Customer Name: ").strip()

        if not self.validate_name(customer_name):
            print("Invalid customer name.")
            return

        phone = input("Enter Phone Number: ").strip()

        if not self.validate_phone(phone):
            print("Invalid phone number.")
            return

        customer = Customer(
            customer_id,
            customer_name,
            phone
        )

        self.customers.append(customer)

        print("Customer registered successfully.")

    def view_customers(self):

        print("\n--- Customer List ---")

        if not self.customers:
            print("No customers available.")
            return

        print(
            f"{'Customer ID':<12}"
            f"{'Customer Name':<25}"
            f"{'Phone':<15}"
        )

        print("-" * 52)

        for customer in self.customers:
            customer.display()

    def update_customer(self):

        print("\n--- Update Customer ---")

        customer_id = input("Enter Customer ID: ").strip().upper()

        customer = self.find_customer(customer_id)

        if not customer:
            print("Customer not found.")
            return

        new_name = input(
            "Enter New Name (press Enter to keep current): "
        ).strip()

        if new_name:

            if not self.validate_name(new_name):
                print("Invalid customer name.")
                return

            customer.customer_name = new_name

        new_phone = input(
            "Enter New Phone (press Enter to keep current): "
        ).strip()

        if new_phone:

            if not self.validate_phone(new_phone):
                print("Invalid phone number.")
                return

            customer.phone = new_phone

        print("Customer updated successfully.")

    def delete_customer(self):

        print("\n--- Delete Customer ---")

        customer_id = input("Enter Customer ID: ").strip().upper()

        customer = self.find_customer(customer_id)

        if not customer:
            print("Customer not found.")
            return

        rented_vehicles = linear_search_exact(
            self.vehicles,
            "rented_by",
            customer_id
        )

        if rented_vehicles:
            print("Cannot delete customer with an active rental.")
            return

        self.customers.remove(customer)

        print("Customer deleted successfully.")

    # =====================================================
    # VEHICLE MANAGEMENT
    # =====================================================

    def register_vehicle(self):

        print("\n--- Register Vehicle ---")

        registration = input(
            "Enter Registration Number: "
        ).strip().upper()

        if not self.validate_registration(registration):
            print("Invalid registration number.")
            return

        if self.find_vehicle(registration):
            print("Vehicle already exists.")
            return

        model = input("Enter Vehicle Model: ").strip()

        if not self.validate_model(model):
            print("Invalid vehicle model.")
            return

        vehicle_type = input(
            "Enter Vehicle Type (Car/SUV/Van/Motorcycle/Truck): "
        ).strip()

        vehicle_type = self.canonical_vehicle_type(vehicle_type)

        if not vehicle_type:
            print("Invalid vehicle type.")
            return

        vehicle = Vehicle(
            registration,
            model,
            vehicle_type
        )

        self.vehicles.append(vehicle)

        print("Vehicle registered successfully.")

    def view_vehicles(self):

        print("\n--- Vehicle Inventory ---")

        if not self.vehicles:
            print("No vehicles available.")
            return

        print(
            f"{'Registration':<18}"
            f"{'Model':<20}"
            f"{'Type':<15}"
            f"{'Status':<15}"
            f"{'Rented By':<15}"
        )

        print("-" * 83)

        for vehicle in self.vehicles:
            vehicle.display()

    def update_vehicle(self):

        print("\n--- Update Vehicle ---")

        registration = input(
            "Enter Registration Number: "
        ).strip().upper()

        vehicle = self.find_vehicle(registration)

        if not vehicle:
            print("Vehicle not found.")
            return

        new_model = input(
            "Enter New Model (press Enter to keep current): "
        ).strip()

        if new_model:

            if not self.validate_model(new_model):
                print("Invalid vehicle model.")
                return

            vehicle.vehicle_model = new_model

        new_type = input(
            "Enter New Type (press Enter to keep current): "
        ).strip()

        if new_type:

            new_type = self.canonical_vehicle_type(new_type)

            if not new_type:
                print("Invalid vehicle type.")
                return

            vehicle.vehicle_type = new_type

        print("Vehicle updated successfully.")

    def delete_vehicle(self):

        print("\n--- Delete Vehicle ---")

        registration = input(
            "Enter Registration Number: "
        ).strip().upper()

        vehicle = self.find_vehicle(registration)

        if not vehicle:
            print("Vehicle not found.")
            return

        if vehicle.status == "Rented":
            print("Cannot delete a rented vehicle.")
            return

        self.vehicles.remove(vehicle)

        print("Vehicle deleted successfully.")

    # =====================================================
    # VEHICLE SEARCH OPERATIONS
    # =====================================================

    def search_vehicle(self):

        print("\n--- Search Vehicle ---")

        print("1. Search by Registration Number")
        print("2. Search by Vehicle Model")

        choice = input("Enter choice: ").strip()

        if choice == "1":

            value = input(
                "Enter Registration Number: "
            ).strip()

            results = linear_search_exact(
                self.vehicles,
                "registration_number",
                value
            )

        elif choice == "2":

            value = input(
                "Enter Vehicle Model: "
            ).strip()

            results = linear_search_contains(
                self.vehicles,
                "vehicle_model",
                value
            )

        else:
            print("Invalid choice.")
            return

        if not results:
            print("No matching vehicles found.")
            return

        print("\nSearch Results:")

        for vehicle in results:
            vehicle.display()

    def search_available_vehicles(self):

        print("\n--- Available Vehicles ---")

        results = linear_search_exact(
            self.vehicles,
            "status",
            "Available"
        )

        if not results:
            print("No available vehicles.")
            return

        for vehicle in results:
            vehicle.display()

    # =====================================================
    # RENT VEHICLE
    # =====================================================

    def rent_vehicle(self):

        print("\n--- Rent Vehicle ---")

        customer_id = input(
            "Enter Customer ID: "
        ).strip().upper()

        customer = self.find_customer(customer_id)

        if not customer:
            print("Customer not found.")
            return

        registration = input(
            "Enter Vehicle Registration Number: "
        ).strip().upper()

        vehicle = self.find_vehicle(registration)

        if not vehicle:
            print("Vehicle not found.")
            return

        if vehicle.rent(customer_id):
            print("Vehicle rented successfully.")
        else:
            print("Vehicle is already rented.")

    # =====================================================
    # RETURN VEHICLE
    # =====================================================

    def return_vehicle(self):

        print("\n--- Return Vehicle ---")

        registration = input(
            "Enter Vehicle Registration Number: "
        ).strip().upper()

        vehicle = self.find_vehicle(registration)

        if not vehicle:
            print("Vehicle not found.")
            return

        if vehicle.return_vehicle():
            print("Vehicle returned successfully.")
        else:
            print("Vehicle is not currently rented.")

    # =====================================================
    # MAIN MENU
    # =====================================================

    def menu(self):

        while True:

            print("\n====================================")
            print(" ABC VEHICLE RENTAL MANAGEMENT SYSTEM")
            print("====================================")

            print("1. Register Customer")
            print("2. View Customers")
            print("3. Update Customer")
            print("4. Delete Customer")
            print("5. Register Vehicle")
            print("6. View Vehicles")
            print("7. Update Vehicle")
            print("8. Delete Vehicle")
            print("9. Search Vehicle")
            print("10. View Available Vehicles")
            print("11. Rent Vehicle")
            print("12. Return Vehicle")
            print("0. Exit")

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                self.register_customer()

            elif choice == "2":
                self.view_customers()

            elif choice == "3":
                self.update_customer()

            elif choice == "4":
                self.delete_customer()

            elif choice == "5":
                self.register_vehicle()

            elif choice == "6":
                self.view_vehicles()

            elif choice == "7":
                self.update_vehicle()

            elif choice == "8":
                self.delete_vehicle()

            elif choice == "9":
                self.search_vehicle()

            elif choice == "10":
                self.search_available_vehicles()

            elif choice == "11":
                self.rent_vehicle()

            elif choice == "12":
                self.return_vehicle()

            elif choice == "0":
                print("Thank you for using ABC Vehicle Rental System.")
                break

            else:
                print("Invalid choice. Please try again.")


# =========================================================
# PROGRAM EXECUTION
# =========================================================

if __name__ == "__main__":

    system = VehicleRentalSystem()
    system.menu()