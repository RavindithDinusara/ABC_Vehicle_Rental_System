
class VehicleController:

    def __init__(self, vehicle_model, rental_controller=None):
        self.vehicle_model = vehicle_model
        self.rental_controller = rental_controller

    def register_vehicle(self, vehicle_data):
        return self.vehicle_model.register_vehicle(vehicle_data)

    def get_all_vehicles(self):
        return self.vehicle_model.get_all()

    def get_available_vehicles(self):
        return self.vehicle_model.get_available_vehicles()

    def search_vehicles(self, keyword, available_only=False):
        return self.vehicle_model.search(keyword, available_only)

    def get_vehicle(self, registration):
        vehicle = self.vehicle_model.find_by_registration(registration)

        if not vehicle:
            raise ValueError("Vehicle not found.")

        return vehicle

    def update_vehicle(self, registration, vehicle_data):
        return self.vehicle_model.update_vehicle(
            registration,
            vehicle_data
        )

    def delete_vehicle(self, registration):

        if self.rental_controller:
            rentals = self.rental_controller.get_all_rentals()

            for rental in rentals:
                rental_registration = str(
                    rental.get("registration_number", "")
                ).strip().casefold()

                if rental_registration == str(
                    registration
                ).strip().casefold():
                    raise ValueError(
                        "This vehicle cannot be deleted because "
                        "rental records are associated with it."
                    )

        return self.vehicle_model.delete_vehicle(registration)
