from tkinter import messagebox
import math
from database.json_database import JSONDatabase
from tk_helpers import *

class Settings:
    # Store and persist the late-fee configuration.
    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.settings = self.db.load_settings()

    def get_late_fee(self):
        # Validate the late fee loaded from JSON.
        try:
            amount = float(self.settings.get("late_fee_per_day", 500.00))
        except (TypeError, ValueError) as e:
            raise ValueError("Stored late fee setting is invalid.") from e

        if not math.isfinite(amount) or amount < 0:
            raise ValueError("Stored late fee must be a finite non-negative amount.")
        return amount

    def update_late_fee(self, amount):
        # Convert the input into a numeric value.
        try:
            amount = float(amount)
        except (TypeError, ValueError) as e:
            raise ValueError("Enter a valid late fee amount.") from e

        # Reject negative, infinite and NaN values.
        if not math.isfinite(amount):
            raise ValueError("Late fee must be a finite number.")
        if amount < 0:
            raise ValueError("Late fee cannot be negative.")

        # Prepare updated settings without changing current settings yet.
        new_settings = dict(self.settings)
        new_settings["late_fee_per_day"] = amount

        # Save first. Only update memory after successful saving.
        try:
            self.db.save_settings(new_settings)
        except Exception as e:
            raise RuntimeError("Late fee settings could not be saved.") from e
        self.settings = new_settings
        return amount

class SettingsPage:
    # Provide the Tkinter page for editing system settings.
    def __init__(self, parent, settings):
        self.parent = parent
        self.settings = settings
        self._build()
        self._load()
    def _build(self):
        widgets = build_settings_page(self.parent,self.save_settings)
        self.late_fee_entry = widgets["late_fee_entry"]

    def _load(self):
        try:
            amount = self.settings.get_late_fee()
            self.late_fee_entry.delete(0, "end")
            self.late_fee_entry.insert(0, str(amount))
        except (ValueError, TypeError, RuntimeError) as e:
            messagebox.showerror("Settings Error",f"Unable to load settings:\n{e}")
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while loading settings.")

    def save_settings(self):
        amount = self.late_fee_entry.get().strip()
        try:
            saved = self.settings.update_late_fee(amount)
            messagebox.showinfo("Settings Saved","Late return fee updated successfully.\n\n"f"New late fee: LKR {saved:,.2f} per day")
            self._load()
        except (ValueError, TypeError, RuntimeError) as e:
            messagebox.showerror("Invalid Setting",str(e))
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while saving settings.")