# Vehicle module — linear search defined and used in this file

import re
import tkinter as tk
from tkinter import ttk, messagebox
from database.json_database import JSONDatabase
from tk_helpers import (
    HoverButton, PlaceholderEntry, ScrollableFrame,
    blue_button, teal_button, red_button, light_button,
    section_title, form_field, table_header, clear_children,
    BG_WHITE, BG_HEADER_ROW, BG_ROW_SELECTED, BG_DISABLED,
    FG_DARK, FG_MEDIUM, FG_LIGHT, FG_MUTED,
    STATUS_AVAILABLE, STATUS_RENTED,
    FONT_TITLE, FONT_BODY, FONT_BOLD, FONT_SMALL_BOLD,
)


# ---------- LINEAR SEARCH HELPERS ----------

def linear_search_exact(data, search_key, search_value):
    """Find all records where search_key == search_value (case-insensitive)."""
    if not search_key or search_value is None:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            if isinstance(record, dict):
                raw = record.get(search_key, "")
            else:
                raw = getattr(record, search_key, "")
            if raw is None:
                continue
            current = str(raw).strip().casefold()
            if current and current == target:
                results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


def linear_search_any_field(data, fields, search_value):
    """Find all records where ANY field contains search_value (case-insensitive)."""
    if not fields:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []

    results = []
    try:
        for record in data:
            matched = False
            for field in fields:
                if isinstance(record, dict):
                    raw = record.get(field, "")
                else:
                    raw = getattr(record, field, "")
                if raw is None:
                    continue
                if target in str(raw).casefold():
                    matched = True
                    break
            if matched:
                results.append(record)
    except (TypeError, AttributeError):
        return []
    return results


# ---------- VEHICLE DOMAIN ----------

class Vehicle:
    """Vehicle records and business rules."""

    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.vehicles = self.db.load_vehicles()
        self.rental = None

    def get_all(self):
        return self.vehicles

    def generate_vehicle_id(self):
        highest = 0
        for v in self.vehicles:
            vid = str(v.get("vehicle_id", ""))
            m = re.fullmatch(r"V(\d+)", vid, re.IGNORECASE)
            if m:
                if int(m.group(1)) > highest:
                    highest = int(m.group(1))
        return f"V{highest + 1:06d}"

    def validate_daily_rate(self, value):
        try:
            rate = float(value)
            if rate <= 0:
                raise ValueError
            return rate
        except (TypeError, ValueError):
            raise ValueError("Enter a valid daily rental price greater than zero.")

    def find_by_registration(self, registration):
        # Uses linear search (exact match, case-insensitive)
        matches = linear_search_exact(self.vehicles, "registration_number",
                                       registration)
        if matches:
            return matches[0]
        return None

    def register_vehicle(self, vehicle):
        reg = str(vehicle.get("registration_number", "")).strip().upper()
        model = str(vehicle.get("vehicle_model", "")).strip()
        vtype = str(vehicle.get("vehicle_type", "")).strip()
        if not reg or not model or not vtype:
            raise ValueError("All vehicle fields are required.")
        if self.find_by_registration(reg):
            raise ValueError("A vehicle with this registration number already exists.")
        daily_rate = self.validate_daily_rate(vehicle.get("daily_rate", 0))
        record = {
            "vehicle_id": self.generate_vehicle_id(),
            "registration_number": reg,
            "vehicle_model": model,
            "vehicle_type": vtype,
            "daily_rate": daily_rate,
            "status": "Available",
            "rented_by": None,
            "rental_date": None,
            "expected_return_date": None,
            "estimated_rental_fee": 0.00,
        }
        self.vehicles.append(record)
        self.db.save_vehicles(self.vehicles)
        return record

    def update_vehicle(self, registration, vehicle_data):
        v = self.find_by_registration(registration)
        if not v:
            raise ValueError("Vehicle not found.")
        if v.get("status") == "Rented":
            raise ValueError("A rented vehicle cannot be updated.")
        new_reg = str(vehicle_data.get("registration_number", registration)).strip().upper()
        model = str(vehicle_data.get("vehicle_model", "")).strip()
        vtype = str(vehicle_data.get("vehicle_type", "")).strip()
        if not new_reg:
            raise ValueError("Vehicle registration number is required.")
        if not model or not vtype:
            raise ValueError("Vehicle model and type are required.")

        # Duplicate check with linear search
        if new_reg != v.get("registration_number", "").upper():
            duplicates = linear_search_exact(self.vehicles,
                                              "registration_number", new_reg)
            if duplicates:
                raise ValueError("Another vehicle with this registration already exists.")

        daily_rate = self.validate_daily_rate(vehicle_data.get("daily_rate", 0))
        v["registration_number"] = new_reg
        v["vehicle_model"] = model
        v["vehicle_type"] = vtype
        v["daily_rate"] = daily_rate
        self.db.save_vehicles(self.vehicles)
        return v

    def delete_vehicle(self, registration):
        v = self.find_by_registration(registration)
        if not v:
            raise ValueError("Vehicle not found.")
        if v.get("status") == "Rented":
            raise ValueError("A rented vehicle cannot be deleted.")
        if self.rental is None:
            raise RuntimeError("Cannot verify deletion safety: rental not connected.")

        # Uses linear search to detect rental history for this vehicle
        matches = linear_search_exact(self.rental.get_all(), "registration_number",
                                       registration)
        if matches:
            raise ValueError(
                "This vehicle cannot be deleted because "
                "rental records are associated with it.")

        self.vehicles.remove(v)
        self.db.save_vehicles(self.vehicles)
        return v

    def search(self, keyword, available_only=False):
        # Uses linear search (substring across registration and model)
        keyword = str(keyword).strip()
        if keyword:
            results = linear_search_any_field(
                self.vehicles,
                ["registration_number", "vehicle_model"],
                keyword,
            )
        else:
            results = list(self.vehicles)

        if available_only:
            available = []
            for v in results:
                if v.get("status") == "Available":
                    available.append(v)
            return available
        return results

    def save(self):
        self.db.save_vehicles(self.vehicles)


# ---------- VEHICLE PAGE ----------

class VehiclePage:
    """Tkinter page for vehicle management."""

    def __init__(self, parent, vehicle):
        self.parent = parent
        self.vehicle = vehicle
        self.selected_registration = None
        self._build()
        self._load()

    def _build(self):
        form = tk.Frame(self.parent, bg=BG_WHITE)
        form.pack(fill="x", pady=(0, 16))
        section_title(form, "Vehicle Details")

        fields = tk.Frame(form, bg=BG_WHITE)
        fields.pack(fill="x", padx=12, pady=(0, 10))

        id_box = tk.Frame(fields, bg=BG_WHITE)
        id_box.pack(side="left", fill="x", expand=True, padx=6)
        tk.Label(id_box, text="Vehicle ID", font=FONT_BOLD,
                 fg=FG_MEDIUM, bg=BG_WHITE, anchor="w").pack(fill="x", pady=(0, 4))
        self.id_label = tk.Label(id_box, text="Auto-generated",
                                 bg=BG_DISABLED, fg=FG_LIGHT,
                                 anchor="w", font=FONT_BODY)
        self.id_label.pack(fill="x", ipady=6)

        self.reg_entry = form_field(fields, "Registration Number")
        self.model_entry = form_field(fields, "Vehicle Model")
        self.type_entry = form_field(fields, "Vehicle Type")

        rate_row = tk.Frame(form, bg=BG_WHITE)
        rate_row.pack(fill="x", padx=12, pady=(0, 10))
        self.rate_entry = form_field(rate_row, "Daily Rental Price (LKR)")

        actions = tk.Frame(form, bg=BG_WHITE)
        actions.pack(fill="x", padx=18, pady=(0, 16))
        blue_button(actions, "Register Vehicle", self.register, 16).pack(side="left", ipady=5)
        teal_button(actions, "Update Vehicle", self.update, 15).pack(side="left", padx=8, ipady=5)
        red_button(actions, "Delete Vehicle", self.delete, 14).pack(side="left", ipady=5)
        light_button(actions, "Clear", self.clear, 9).pack(side="left", padx=8, ipady=5)

        directory = tk.Frame(self.parent, bg=BG_WHITE)
        directory.pack(fill="both", expand=True)

        top = tk.Frame(directory, bg=BG_WHITE)
        top.pack(fill="x", padx=18, pady=(16, 10))
        tk.Label(top, text="Vehicle Inventory", font=FONT_TITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(side="left")
        self.count_label = tk.Label(top, text="0 vehicles",
                                    font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE)
        self.count_label.pack(side="right")

        search_row = tk.Frame(directory, bg=BG_WHITE)
        search_row.pack(fill="x", padx=18, pady=(0, 10))
        self.search_entry = PlaceholderEntry(
            search_row, font=FONT_BODY,
            placeholder="Search registration or model...")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.search_entry.bind("<KeyRelease>", self._on_search)

        self.filter_menu = ttk.Combobox(
            search_row, values=["All Vehicles", "Available", "Rented"],
            state="readonly", width=14, font=FONT_BODY)
        self.filter_menu.set("All Vehicles")
        self.filter_menu.pack(side="left", padx=10)
        self.filter_menu.bind("<<ComboboxSelected>>", self._on_filter)

        light_button(search_row, "Refresh", self.reset_filters, 10).pack(side="left", ipady=5)

        table_wrapper = tk.Frame(directory, bg=BG_WHITE)
        table_wrapper.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        table_header(table_wrapper, ["VEHICLE ID", "REGISTRATION", "MODEL",
                                      "TYPE", "DAILY RATE", "STATUS"])
        self.rows_frame = ScrollableFrame(table_wrapper, bg=BG_WHITE)
        self.rows_frame.pack(fill="both", expand=True)

    def _load(self):
        self._display(self.vehicle.get_all())

    def _filtered(self):
        keyword = self.search_entry.get().strip()
        choice = self.filter_menu.get()
        available_only = choice == "Available"
        result = self.vehicle.search(keyword, available_only=available_only)
        if choice == "Rented":
            rented = []
            for v in result:
                if v.get("status") == "Rented":
                    rented.append(v)
            result = rented
        return result

    def _display(self, vehicles):
        clear_children(self.rows_frame)
        self.count_label.configure(text=f"{len(vehicles)} vehicles")
        if not vehicles:
            tk.Label(self.rows_frame, text="No matching vehicles found.",
                     font=FONT_BODY, fg=FG_MUTED, bg=BG_WHITE).pack(pady=30)
            return
        for v in vehicles:
            reg = v.get("registration_number", "")
            status = v.get("status", "Available")
            bg = BG_ROW_SELECTED if reg == self.selected_registration else BG_WHITE
            row = tk.Frame(self.rows_frame, bg=bg, cursor="hand2")
            row.pack(fill="x", padx=3, pady=2)
            values = [
                v.get("vehicle_id", ""),
                reg,
                v.get("vehicle_model", ""),
                v.get("vehicle_type", ""),
                f'{float(v.get("daily_rate", 0)):,.2f}',
                status,
            ]
            for i, val in enumerate(values):
                fg = STATUS_AVAILABLE if (i == 5 and status == "Available") else (
                     STATUS_RENTED if (i == 5 and status == "Rented") else FG_MEDIUM)
                cell = tk.Label(row, text=str(val), font=FONT_BODY,
                                fg=fg, bg=bg, anchor="w", cursor="hand2")
                cell.pack(side="left", fill="x", expand=True, padx=8, pady=8)
                cell.bind("<Button-1>", lambda e, r=v: self._select(r))
            row.bind("<Button-1>", lambda e, r=v: self._select(r))

    def _select(self, vehicle):
        self.selected_registration = vehicle.get("registration_number")
        self.id_label.configure(text=vehicle.get("vehicle_id", ""), fg=FG_DARK)
        self.reg_entry.delete(0, "end")
        self.reg_entry.insert(0, vehicle.get("registration_number", ""))
        self.model_entry.delete(0, "end")
        self.model_entry.insert(0, vehicle.get("vehicle_model", ""))
        self.type_entry.delete(0, "end")
        self.type_entry.insert(0, vehicle.get("vehicle_type", ""))
        self.rate_entry.delete(0, "end")
        self.rate_entry.insert(0, str(vehicle.get("daily_rate", "")))
        self._display(self._filtered())

    def _on_search(self, event=None):
        self._display(self._filtered())

    def _on_filter(self, event=None):
        self._display(self._filtered())

    def reset_filters(self):
        self.search_entry.delete(0, "end")
        self.filter_menu.set("All Vehicles")
        self._load()

    def clear(self):
        self.selected_registration = None
        self.id_label.configure(text="Auto-generated", fg=FG_LIGHT)
        self.reg_entry.delete(0, "end")
        self.model_entry.delete(0, "end")
        self.type_entry.delete(0, "end")
        self.rate_entry.delete(0, "end")
        self._display(self._filtered())

    def register(self):
        data = {
            "registration_number": self.reg_entry.get().strip().upper(),
            "vehicle_model": self.model_entry.get().strip(),
            "vehicle_type": self.type_entry.get().strip(),
            "daily_rate": self.rate_entry.get().strip(),
        }
        if not messagebox.askyesno("Confirm Registration",
                                    "Register this vehicle?"):
            return
        try:
            created = self.vehicle.register_vehicle(data)
            messagebox.showinfo("Registration Successful",
                                f"Vehicle registered.\n\nVehicle ID: {created['vehicle_id']}")
            self.clear()
            self.reset_filters()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Registration Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))

    def update(self):
        if not self.selected_registration:
            messagebox.showwarning("No Selection", "Click a vehicle row first.")
            return
        data = {
            "registration_number": self.reg_entry.get().strip().upper(),
            "vehicle_model": self.model_entry.get().strip(),
            "vehicle_type": self.type_entry.get().strip(),
            "daily_rate": self.rate_entry.get().strip(),
        }
        if not messagebox.askyesno("Confirm Update",
                                    f"Update {self.selected_registration}?"):
            return
        try:
            self.vehicle.update_vehicle(self.selected_registration, data)
            messagebox.showinfo("Update Successful", "Vehicle updated successfully.")
            self.clear()
            self._display(self._filtered())
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Update Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))

    def delete(self):
        if not self.selected_registration:
            messagebox.showwarning("No Selection", "Click a vehicle row first.")
            return
        if not messagebox.askyesno("Confirm Deletion",
                                    f"Delete {self.selected_registration}?"):
            return
        try:
            self.vehicle.delete_vehicle(self.selected_registration)
            messagebox.showinfo("Deletion Successful", "Vehicle deleted successfully.")
            self.clear()
            self._display(self._filtered())
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Deletion Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))