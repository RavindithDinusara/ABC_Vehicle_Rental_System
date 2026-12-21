
from datetime import datetime
from database.json_database import JSONDatabase


class RentalModel:

    def __init__(self, database=None, vehicle_model=None):
        self.db = database or JSONDatabase()
        self.vehicle_model = vehicle_model
        self.rentals = self.db.load_rentals()

    def get_all(self):
        return self.rentals

    def get_active_rentals(self):
        return [
            rental for rental in self.rentals
            if rental.get("status") == "Rented"
        ]

    def get_completed_rentals(self):
        return [
            rental for rental in self.rentals
            if rental.get("status") == "Returned"
        ]

    def create_rental(
        self,
        customer,
        vehicle,
        rental_date,
        expected_return_date
    ):
        if not customer or not vehicle:
            raise ValueError("Select a valid customer and vehicle.")

        if not self.vehicle_model:
            raise RuntimeError("Vehicle model is not connected.")

        if vehicle.get("status") != "Available":
            raise ValueError("Vehicle is not available.")

        try:
            start = datetime.strptime(rental_date, "%Y-%m-%d").date()
            end = datetime.strptime(
                expected_return_date, "%Y-%m-%d"
            ).date()
        except ValueError as error:
            raise ValueError("Dates must use YYYY-MM-DD format.") from error

        if end < start:
            raise ValueError("Return date cannot be before rental date.")

        daily_rate = float(vehicle["daily_rate"])
        rental_days = max(1, (end - start).days)
        rental_fee = daily_rate * rental_days

        rental = {
            "rental_id": f"R{len(self.rentals) + 1:05d}",
            "customer_id": customer["customer_id"],
            "customer_name": customer["customer_name"],
            "registration_number": vehicle["registration_number"],
            "vehicle_model": vehicle["vehicle_model"],
            "daily_rate": daily_rate,
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "actual_return_date": None,
            "rental_days": rental_days,
            "rental_fee": rental_fee,
            "late_days": 0,
            "late_fee": 0.0,
            "total_fee": rental_fee,
            "status": "Rented"
        }

        vehicle.update({
            "status": "Rented",
            "rented_by": customer["customer_id"],
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "estimated_rental_fee": rental_fee
        })

        self.rentals.append(rental)

        self.vehicle_model.save()
        self.db.save_rentals(self.rentals)

        return rental
