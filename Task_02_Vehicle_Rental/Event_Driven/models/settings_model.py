
from database.json_database import JSONDatabase


class SettingsModel:

    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.settings = self.db.load_settings()

    def get_late_fee(self):
        return float(self.settings.get("late_fee_per_day", 500.00))

    def update_late_fee(self, amount):
        try:
            amount = float(amount)

            if amount < 0:
                raise ValueError("Late fee cannot be negative.")

            self.settings["late_fee_per_day"] = amount
            self.db.save_settings(self.settings)

        except (TypeError, ValueError) as error:
            raise ValueError("Enter a valid late fee amount.") from error

        return amount
