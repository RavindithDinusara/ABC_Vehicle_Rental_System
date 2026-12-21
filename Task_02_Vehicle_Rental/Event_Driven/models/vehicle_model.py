
import re
from database.json_database import JSONDatabase


class VehicleModel:

    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.vehicles = self.db.load_vehicles()

    def get_all(self):
        return self.vehicles

    def generate_vehicle_id(self):
        highest_id = 0

        for vehicle in self.vehicles:
            vehicle_id = str(vehicle.get("vehicle_id", ""))

            match = re.fullmatch(
                r"V(\d+)",
                vehicle_id,
                re.IGNORECASE
            )

            if match:
                highest_id = max(
                    highest_id,
                    int(match.group(1))
                )

        return f"V{highest_id + 1:06d}"

    def register_vehicle(self, vehicle):

        registration = str(
            vehicle.get("registration_number", "")
        ).strip().upper()

        model = str(
            vehicle.get("vehicle_model", "")
        ).strip()

        vehicle_type = str(
            vehicle.get("vehicle_type", "")
        ).strip()

        if not registration or not model or not vehicle_type:
            raise ValueError("All vehicle fields are required.")

        if self.find_by_registration(registration):
            raise ValueError(
                "A vehicle with this registration number already exists."
            )

        daily_rate = self.validate_daily_rate(
            vehicle.get("daily_rate", 0)
        )

        record = {
            "vehicle_id": self.generate_vehicle_id(),
            "registration_number": registration,
            "vehicle_model": model,
            "vehicle_type": vehicle_type,
            "daily_rate": daily_rate,
            "status": "Available",
            "rented_by": None,
            "rental_date": None,
            "expected_return_date": None,
            "estimated_rental_fee": 0.00
        }

        self.vehicles.append(record)
        self.db.save_vehicles(self.vehicles)

        return record

    def validate_daily_rate(self, value):

        try:
            daily_rate = float(value)

            if daily_rate <= 0:
                raise ValueError

            return daily_rate

        except (TypeError, ValueError):
            raise ValueError(
                "Enter a valid daily rental price greater than zero."
            )

    def find_by_registration(self, registration):

        target = str(registration).strip().upper()

        return next(
            (
                vehicle
                for vehicle in self.vehicles
                if str(
                    vehicle.get("registration_number", "")
                ).strip().upper() == target
            ),
            None
        )

    def update_vehicle(self, registration, vehicle_data):

        vehicle = self.find_by_registration(registration)

        if not vehicle:
            raise ValueError("Vehicle not found.")

        if vehicle.get("status") == "Rented":
            raise ValueError(
                "A rented vehicle cannot be updated."
            )

        new_registration = str(
            vehicle_data.get("registration_number", registration)
        ).strip().upper()

        model = str(
            vehicle_data.get("vehicle_model", "")
        ).strip()

        vehicle_type = str(
            vehicle_data.get("vehicle_type", "")
        ).strip()

        if not new_registration:
            raise ValueError(
                "Vehicle registration number is required."
            )

        if not model or not vehicle_type:
            raise ValueError(
                "Vehicle model and type are required."
            )

        for existing_vehicle in self.vehicles:

            if existing_vehicle is vehicle:
                continue

            existing_registration = str(
                existing_vehicle.get("registration_number", "")
            ).strip().upper()

            if existing_registration == new_registration:
                raise ValueError(
                    "Another vehicle with this registration number already exists."
                )

        daily_rate = self.validate_daily_rate(
            vehicle_data.get("daily_rate", 0)
        )

        vehicle["registration_number"] = new_registration
        vehicle["vehicle_model"] = model
        vehicle["vehicle_type"] = vehicle_type
        vehicle["daily_rate"] = daily_rate

        self.db.save_vehicles(self.vehicles)

        return vehicle

    def delete_vehicle(self, registration):

        vehicle = self.find_by_registration(registration)

        if not vehicle:
            raise ValueError("Vehicle not found.")

        if vehicle.get("status") == "Rented":
            raise ValueError(
                "A rented vehicle cannot be deleted."
            )

        self.vehicles.remove(vehicle)
        self.db.save_vehicles(self.vehicles)

        return vehicle

    def search(self, keyword, available_only=False):

        keyword = str(keyword).strip().casefold()

        results = [
            vehicle
            for vehicle in self.vehicles
            if keyword in str(
                vehicle.get("registration_number", "")
            ).casefold()
            or keyword in str(
                vehicle.get("vehicle_model", "")
            ).casefold()
        ]

        if available_only:
            results = [
                vehicle
                for vehicle in results
                if vehicle.get("status") == "Available"
            ]

        return results

    def get_available_vehicles(self):

        return [
            vehicle
            for vehicle in self.vehicles
            if vehicle.get("status") == "Available"
        ]

    def save(self):
        self.db.save_vehicles(self.vehicles)
