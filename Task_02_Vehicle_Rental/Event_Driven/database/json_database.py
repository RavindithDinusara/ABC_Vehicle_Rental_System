
import json
from pathlib import Path
from typing import Any


class JSONDatabase:
    """Handles permanent JSON storage."""

    def __init__(self):
        self.database_dir = Path(__file__).resolve().parent
        self.initialize_database()

    def initialize_database(self):
        self.database_dir.mkdir(parents=True, exist_ok=True)

        default_data = {
            "customers.json": [],
            "vehicles.json": [],
            "rentals.json": [],
            "settings.json": {
                "late_fee_per_day": 500.00
            }
        }

        for filename, default_value in default_data.items():
            file_path = self.database_dir / filename

            # Create missing or empty files only.
            if not file_path.exists() or file_path.stat().st_size == 0:
                self.save(filename, default_value)

    def load(self, filename: str) -> Any:
        file_path = self.database_dir / filename

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"{filename} contains invalid JSON. "
                "Please check or repair the file."
            ) from error

        except OSError as error:
            raise RuntimeError(
                f"Unable to read {filename}: {error}"
            ) from error

    def save(self, filename: str, data: Any):
        file_path = self.database_dir / filename
        temporary_path = file_path.with_suffix(".tmp")

        try:
            with open(temporary_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
                file.flush()

            temporary_path.replace(file_path)

        except (OSError, TypeError, ValueError) as error:
            if temporary_path.exists():
                temporary_path.unlink()

            raise RuntimeError(
                f"Unable to save {filename}: {error}"
            ) from error

    def load_customers(self):
        return self.load("customers.json")

    def save_customers(self, customers):
        self.save("customers.json", customers)

    def load_vehicles(self):
        return self.load("vehicles.json")

    def save_vehicles(self, vehicles):
        self.save("vehicles.json", vehicles)

    def load_rentals(self):
        return self.load("rentals.json")

    def save_rentals(self, rentals):
        self.save("rentals.json", rentals)

    def load_settings(self):
        return self.load("settings.json")

    def save_settings(self, settings):
        self.save("settings.json", settings)
