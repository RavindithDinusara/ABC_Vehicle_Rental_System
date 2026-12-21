
from datetime import datetime


class ReturnModel:

    def __init__(self, rental_model, vehicle_model, settings_model):
        self.rental_model = rental_model
        self.vehicle_model = vehicle_model
        self.settings_model = settings_model

    def get_active_rentals(self):
        return self.rental_model.get_active_rentals()

    def get_completed_rentals(self):
        return self.rental_model.get_completed_rentals()

    def process_return(self, registration, actual_return_date):
        registration = str(registration).strip().upper()

        rental = next(
            (
                item for item in self.rental_model.rentals
                if item.get("registration_number", "").upper() == registration
                and item.get("status") == "Rented"
            ),
            None
        )

        if not rental:
            raise ValueError("No active rental found for this vehicle.")

        try:
            actual_date = datetime.strptime(
                actual_return_date, "%Y-%m-%d"
            ).date()

            rental_date = datetime.strptime(
                rental["rental_date"], "%Y-%m-%d"
            ).date()

            expected_date = datetime.strptime(
                rental["expected_return_date"], "%Y-%m-%d"
            ).date()

        except (ValueError, KeyError) as error:
            raise ValueError("Invalid rental or return date.") from error

        if actual_date < rental_date:
            raise ValueError("Return date cannot be before rental date.")

        late_days = max(0, (actual_date - expected_date).days)
        late_fee = late_days * self.settings_model.get_late_fee()

        rental["actual_return_date"] = actual_return_date
        rental["late_days"] = late_days
        rental["late_fee"] = late_fee
        rental["total_fee"] = (
            float(rental["rental_fee"]) + late_fee
        )
        rental["status"] = "Returned"

        vehicle = self.vehicle_model.find_by_registration(registration)

        if not vehicle:
            raise ValueError("Vehicle record not found.")

        vehicle.update({
            "status": "Available",
            "rented_by": None,
            "rental_date": None,
            "expected_return_date": None,
            "estimated_rental_fee": 0.00
        })

        self.vehicle_model.save()
        self.rental_model.db.save_rentals(
            self.rental_model.rentals
        )

        return rental
