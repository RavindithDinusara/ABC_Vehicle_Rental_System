"""
JSON Database Management
Handles permanent data storage by creating, loading
and saving customer, vehicle, rental and settings records
using JSON files.
"""
import json
from pathlib import Path
from typing import Any

class JSONDatabase:
    # Manage permanent JSON-based application storage.
    def __init__(self):
        # Initialize the database directory and required files.
        self.database_dir = Path(__file__).resolve().parent
        self.initialize_database()

    def initialize_database(self):
        # Create the database directory and initialize missing files.
        self.database_dir.mkdir(parents=True, exist_ok=True)

        # Define the default structure for each database file.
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
            # Create missing or empty files without overwriting existing data.
            if not file_path.exists() or file_path.stat().st_size == 0:
                self.save(filename, default_value)

    def load(self, filename: str) -> Any:
        # Load and return data from the specified JSON file.
        file_path = self.database_dir / filename

        try:
            # Read the JSON file using UTF-8 encoding.
            with open(file_path, "r", encoding="utf-8") as file:
                return json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"{filename} contains invalid JSON. "
                "Please check or repair the file."
            ) from error

        except OSError as error:
            raise RuntimeError(f"Unable to read {filename}: {error}") from error

    def save(self, filename: str, data: Any):
        # Save data to a JSON file using temporary file replacement.
        file_path = self.database_dir / filename
        temporary_path = file_path.with_suffix(".tmp")

        try:
            # Write data to a temporary file before replacing the original.
            with open(temporary_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
                file.flush()
            temporary_path.replace(file_path)

        except (OSError, TypeError, ValueError) as error:
            # Remove the temporary file if saving fails.
            if temporary_path.exists():
                temporary_path.unlink()
            raise RuntimeError(f"Unable to save {filename}: {error}") from error

    def load_customers(self):
        # Load customer records from the database.
        return self.load("customers.json")

    def save_customers(self, customers):
        # Save customer records to the database.
        self.save("customers.json", customers)

    def load_vehicles(self):
        # Load vehicle records from the database.
        return self.load("vehicles.json")

    def save_vehicles(self, vehicles):
        # Save vehicle records to the database.
        self.save("vehicles.json", vehicles)

    def load_rentals(self):
        # Load rental records from the database.
        return self.load("rentals.json")

    def save_rentals(self, rentals):
        # Save rental records to the database.
        self.save("rentals.json", rentals)

    def load_settings(self):
        # Load application settings from the database.
        return self.load("settings.json")

    def save_settings(self, settings):
        # Save application settings to the database.
        self.save("settings.json", settings)