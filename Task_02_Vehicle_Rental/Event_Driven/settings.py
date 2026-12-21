import tkinter as tk
from tkinter import messagebox
from database.json_database import JSONDatabase
from tk_helpers import HoverButton, PlaceholderEntry

class Settings:
    #Late-fee configuration storage
    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.settings = self.db.load_settings()

    def get_late_fee(self):
        # Default value
        return float(self.settings.get("late_fee_per_day", 500.00))

    def update_late_fee(self, amount):
        # Validate first
        try:
            amount = float(amount)
        except (TypeError, ValueError) as error:
            raise ValueError("Enter a valid late fee amount.") from error

        if amount < 0:
            raise ValueError("Late fee cannot be negative.")

        # Build the new settings dict and persist to rental_settings.json
        new_settings = dict(self.settings)
        new_settings["late_fee_per_day"] = amount
        self.db.save_settings(new_settings)
        # Only update in-memory after a successful save
        self.settings = new_settings
        return amount

class SettingsPage:
    #Tkinter page for editing system settings
    def __init__(self, parent, settings):
        self.parent = parent
        self.settings = settings
        self.create_interface()
        self.load_settings()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)
        # Settings panel
        panel = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        panel.grid(row=2, column=0, sticky="nw", padx=22, pady=10)
        panel.grid_columnconfigure(0, weight=1)

        tk.Label(panel, text="Rental Fee Configuration",
                 font=("Segoe UI", 14, "bold"),
                 fg="black", bg="#FFFFFF").grid(
            row=0, column=0, sticky="w", padx=20, pady=(18, 6))

        tk.Label(panel, text="Late Return Fee (LKR per day)",
                 font=("Segoe UI", 10, "bold"),
                 fg="black", bg="#FFFFFF").grid(
            row=1, column=0, sticky="w", padx=20, pady=(12, 4))

        self.late_fee_entry = PlaceholderEntry(
            panel, width=28, font=("Segoe UI", 9),
            placeholder="Enter late fee per day")
        self.late_fee_entry.grid(row=2, column=0, sticky="w",
                                 padx=20, pady=5, ipady=6)

        tk.Label(panel,
                 text="This amount is charged for each day a vehicle "
                      "is returned late.",
                 fg="gray", bg="#FFFFFF", wraplength=420,
                 justify="left", font=("Segoe UI", 8)).grid(
            row=3, column=0, sticky="w", padx=20, pady=(4, 12))

        self.save_button = HoverButton(
            panel, text="Save Settings", width=16,
            bg="#2563EB", hover_color="#1D4ED8", fg="white",
            font=("Segoe UI", 9), command=self.save_settings)
        self.save_button.grid(row=4, column=0, sticky="w",
                              padx=20, pady=(5, 18), ipady=5)

    def load_settings(self):
        try:
            current_fee = self.settings.get_late_fee()
            self.late_fee_entry.delete(0, "end")
            self.late_fee_entry.insert(0, str(current_fee))
        except Exception as error:
            messagebox.showerror("Settings Error",
                                 f"Unable to load settings:\n{error}")
    #save to json(file handling)
    def save_settings(self):
        amount = self.late_fee_entry.get().strip()
        try:
            saved_amount = self.settings.update_late_fee(amount)
            messagebox.showinfo(
                "Settings Saved",
                f"Late return fee updated successfully.\n\n"
                f"New late fee: LKR {saved_amount:,.2f} per day\n"
                f"Saved to: data/rental_settings.json")
            self.load_settings()
        except (ValueError, TypeError) as error:
            messagebox.showerror("Invalid Setting", str(error))