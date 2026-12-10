import tkinter as tk
from tkinter import messagebox

from tk_helpers import HoverButton, PlaceholderEntry


class SettingsView:

    def __init__(self, parent, settings_controller):
        self.parent = parent
        self.settings_controller = settings_controller
        self.create_interface()
        self.load_settings()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)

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

        info_panel = tk.Frame(self.parent, bg="#F1F5F9", bd=0)
        info_panel.grid(row=3, column=0, sticky="ew", padx=22, pady=14)

        tk.Label(info_panel, text="How the late fee works",
                 font=("Segoe UI", 12, "bold"),
                 fg="black", bg="#F1F5F9").pack(
            anchor="w", padx=18, pady=(12, 4))

        tk.Label(info_panel,
                 text=("Late Fee = Number of Late Days × Late Fee Per Day\n"
                       "Total Amount = Original Rental Fee + Late Fee"),
                 justify="left", fg="gray", bg="#F1F5F9",
                 font=("Segoe UI", 8)).pack(
            anchor="w", padx=18, pady=(4, 12))

    def load_settings(self):
        try:
            current_fee = self.settings_controller.get_late_fee()
            self.late_fee_entry.delete(0, "end")
            self.late_fee_entry.insert(0, str(current_fee))
        except Exception as error:
            messagebox.showerror("Settings Error",
                                 f"Unable to load settings:\n{error}")

    def save_settings(self):
        amount = self.late_fee_entry.get().strip()
        try:
            saved_amount = self.settings_controller.update_late_fee(amount)
            messagebox.showinfo(
                "Settings Saved",
                f"Late return fee updated successfully.\n\n"
                f"New late fee: LKR {saved_amount:,.2f} per day")
            self.load_settings()
        except (ValueError, TypeError) as error:
            messagebox.showerror("Invalid Setting", str(error))