
class RentalController:

    def __init__(self, customer_model, vehicle_model, rental_model):
        self.customer_model = customer_model
        self.vehicle_model = vehicle_model
        self.rental_model = rental_model

    def create_rental(
        self,
        customer_id,
        registration,
        rental_date,
        expected_return_date
    ):
        customer = self.customer_model.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        vehicle = self.vehicle_model.find_by_registration(registration)

        if not vehicle:
            raise ValueError("Vehicle not found.")

        return self.rental_model.create_rental(
            customer,
            vehicle,
            rental_date,
            expected_return_date
        )

    def get_all_rentals(self):
        return self.rental_model.get_all()

    def get_active_rentals(self):
        return self.rental_model.get_active_rentals()
