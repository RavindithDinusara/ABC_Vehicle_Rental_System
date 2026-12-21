import tkinter as tk
from tkinter import messagebox
from database.json_database import JSONDatabase
from tk_helpers import (
    blue_button, section_title, form_field,
    BG_WHITE, FG_DARK, FG_MEDIUM, FG_LIGHT,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BOLD, FONT_SMALL,
)


class Settings:
    """Late-fee configuration storage."""

    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.settings = self.db.load_settings()

    def get_late_fee(self):
        return float(self.settings.get("late_fee_per_day", 500.00))

    def update_late_fee(self, amount):
        try:
            amount = float(amount)
        except (TypeError, ValueError) as e:
            raise ValueError("Enter a valid late fee amount.") from e
        if amount < 0:
            raise ValueError("Late fee cannot be negative.")
        new_settings = dict(self.settings)
        new_settings["late_fee_per_day"] = amount
        self.db.save_settings(new_settings)
        self.settings = new_settings
        return amount


class SettingsPage:
    """Tkinter page for editing system settings."""

    def __init__(self, parent, settings):
        self.parent = parent
        self.settings = settings
        self._build()
        self._load()

    def _build(self):
        panel = tk.Frame(self.parent, bg=BG_WHITE)
        panel.pack(anchor="nw", padx=22, pady=10)
        panel.configure(width=520)

        tk.Label(panel, text="Rental Fee Configuration",
                 font=FONT_SUBTITLE, fg=FG_DARK, bg=BG_WHITE).pack(
            anchor="w", padx=20, pady=(18, 6))

        fields = tk.Frame(panel, bg=BG_WHITE)
        fields.pack(fill="x", padx=14, pady=(10, 0))

        self.late_fee_entry = form_field(
            fields, "Late Return Fee (LKR per day)",
            placeholder="Enter late fee per day")
        # Also override width for the entry so it doesn't stretch too much
        self.late_fee_entry.configure(width=28)

        tk.Label(panel,
                 text="This amount is charged for each day a vehicle is returned late.",
                 fg=FG_LIGHT, bg=BG_WHITE, wraplength=420,
                 justify="left", font=FONT_SMALL).pack(
            anchor="w", padx=20, pady=(4, 12))

        self.save_button = blue_button(
            panel, "Save Settings", self.save_settings, 16)
        self.save_button.pack(anchor="w", padx=20, pady=(5, 18), ipady=5)

    def _load(self):
        try:
            self.late_fee_entry.delete(0, "end")
            self.late_fee_entry.insert(0, str(self.settings.get_late_fee()))
        except Exception as e:
            messagebox.showerror("Settings Error",
                                 f"Unable to load settings:\n{e}")

    def save_settings(self):
        amount = self.late_fee_entry.get().strip()
        try:
            saved = self.settings.update_late_fee(amount)
            messagebox.showinfo(
                "Settings Saved",
                f"Late return fee updated successfully.\n\n"
                f"New late fee: LKR {saved:,.2f} per day")
            self._load()
        except (ValueError, TypeError) as e:
            messagebox.showerror("Invalid Setting", str(e))