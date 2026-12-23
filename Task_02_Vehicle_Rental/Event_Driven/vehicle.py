# Vehicle management logic and page event handling.
import re
import math
import tkinter as tk
from tkinter import messagebox
from database.json_database import JSONDatabase
from tk_helpers import *

# LINEAR SEARCH HELPERS
def linear_search_exact(data, search_key, search_value):
    # Find all records where search_key equals search_value (case-insensitive).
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
    # Find all records where any field contains search_value (case-insensitive).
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

# VEHICLE DOMAIN
class Vehicle:
    # Manage vehicle records and their business rules.
    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.vehicles = self.db.load_vehicles()
        self.rental = None
    def get_all(self):
        return self.vehicles
    def generate_vehicle_id(self):
        # Generate the next available vehicle ID from existing records.
        highest = 0
        for v in self.vehicles:
            vid = str(v.get("vehicle_id", ""))
            m = re.fullmatch(r"V(\d+)", vid, re.IGNORECASE)
            if m:
                number = int(m.group(1))
                if number > highest:
                    highest = number
        return f"V{highest + 1:06d}"

    def validate_daily_rate(self, value):
        # Reject missing, non-numeric, non-finite and non-positive prices.
        try:
            rate = float(value)
        except (TypeError, ValueError):
            raise ValueError("Enter a valid daily rental price greater than zero.")
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("Enter a valid daily rental price greater than zero.")
        return rate

    def find_by_registration(self, registration):
        # Uses linear search (exact match, case-insensitive).
        matches = linear_search_exact(self.vehicles,"registration_number",registration)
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

        try:
            self.db.save_vehicles(self.vehicles)
        except Exception as e:
            self.vehicles.remove(record)
            raise RuntimeError("Vehicle registration could not be saved.") from e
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

        # Check for duplicate registrations using linear search.
        duplicates = linear_search_exact(self.vehicles,"registration_number",new_reg)

        if any(item is not v for item in duplicates):
            raise ValueError("Another vehicle with this registration already exists.")

        daily_rate = self.validate_daily_rate(vehicle_data.get("daily_rate", 0))

        # Keep the original record for rollback.
        original = dict(v)
        v["registration_number"] = new_reg
        v["vehicle_model"] = model
        v["vehicle_type"] = vtype
        v["daily_rate"] = daily_rate

        try:
            self.db.save_vehicles(self.vehicles)
        except Exception as e:
            v.clear()
            v.update(original)
            raise RuntimeError("Vehicle update could not be saved.") from e
        return v

    def delete_vehicle(self, registration):
        v = self.find_by_registration(registration)
        if not v:
            raise ValueError("Vehicle not found.")
        if v.get("status") == "Rented":
            raise ValueError("A rented vehicle cannot be deleted.")
        if self.rental is None:
            raise RuntimeError("Cannot verify deletion safety: rental not connected.")

        # Check rental history before deleting the vehicle.
        matches = linear_search_exact(self.rental.get_all(),"registration_number",registration)

        if matches:
            raise ValueError("Cannot be deleted because rental records are associated with it.")

        # Preserve the original position for rollback.
        index = self.vehicles.index(v)
        self.vehicles.pop(index)
        try:
            self.db.save_vehicles(self.vehicles)
        except Exception as e:
            self.vehicles.insert(index, v)
            raise RuntimeError("Vehicle deletion could not be saved.") from e
        return v

    def search(self, keyword, available_only=False):
        # Uses linear search (substring across registration and model).
        keyword = str(keyword).strip()
        if keyword:
            results = linear_search_any_field(self.vehicles,["registration_number", "vehicle_model"],keyword)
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

# VEHICLE PAGE
class VehiclePage:
    # Provide the Tkinter page for vehicle management.
    def __init__(self, parent, vehicle):
        self.parent = parent
        self.vehicle = vehicle
        self.selected_registration = None
        self._build()
        self._load()
    def _build(self):
        # All Vehicle page UI creation is handled by tk_helpers.py.
        widgets = build_vehicle_page(
            self.parent,
            register_command=self.register,
            update_command=self.update,
            delete_command=self.delete,
            clear_command=self.clear,
            search_command=self._on_search,
            filter_command=self._on_filter,
            refresh_command=self.reset_filters
        )
        # Store the returned widgets for page event handling.
        self.id_label = widgets["id_label"]
        self.reg_entry = widgets["reg_entry"]
        self.model_entry = widgets["model_entry"]
        self.type_entry = widgets["type_entry"]
        self.rate_entry = widgets["rate_entry"]
        self.count_label = widgets["count_label"]
        self.search_entry = widgets["search_entry"]
        self.filter_menu = widgets["filter_menu"]
        self.rows_frame = widgets["rows_frame"]

    def _load(self):
        self._display(self.vehicle.get_all())

    def _filtered(self):
        keyword = self.search_entry.get().strip()
        choice = self.filter_menu.get()
        available_only = choice == "Available"
        result = self.vehicle.search(keyword,available_only=available_only)

        if choice == "Rented":
            rented = []
            for v in result:
                if v.get("status") == "Rented":
                    rented.append(v)
            result = rented
        return result

    def _display(self, vehicles):
        # Delegate vehicle row design and creation to tk_helpers.py.
        self.count_label.configure(text=f"{len(vehicles)} vehicles")
        display_vehicle_rows(self.rows_frame,vehicles,self.selected_registration,self._select)

    def _select(self, vehicle):
        self.selected_registration = vehicle.get("registration_number")
        set_vehicle_id_display(self.id_label,vehicle.get("vehicle_id", ""))
        self.reg_entry.delete(0, "end")
        self.reg_entry.insert(0,vehicle.get("registration_number", ""))
        self.model_entry.delete(0, "end")
        self.model_entry.insert(0,vehicle.get("vehicle_model", ""))
        self.type_entry.delete(0, "end")
        self.type_entry.insert(0,vehicle.get("vehicle_type", ""))
        self.rate_entry.delete(0, "end")
        self.rate_entry.insert(0,str(vehicle.get("daily_rate", "")))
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
        set_vehicle_id_display(self.id_label)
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
            "daily_rate": self.rate_entry.get().strip()
        }
        if not messagebox.askyesno("Confirm Registration","Register this vehicle?"):
            return
        try:
            created = self.vehicle.register_vehicle(data)
            messagebox.showinfo("Registration Successful",f"Vehicle registered.\n\nVehicle ID: {created['vehicle_id']}")
            self.clear()
            self.reset_filters()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Registration Error",str(e))
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while registering the vehicle.")

    def update(self):
        if not self.selected_registration:
            messagebox.showwarning("No Selection","Click a vehicle row first.")
            return
        data = {
            "registration_number": self.reg_entry.get().strip().upper(),
            "vehicle_model": self.model_entry.get().strip(),
            "vehicle_type": self.type_entry.get().strip(),
            "daily_rate": self.rate_entry.get().strip()
        }
        if not messagebox.askyesno("Confirm Update",f"Update {self.selected_registration}?"):
            return
        try:
            self.vehicle.update_vehicle(self.selected_registration,data)
            messagebox.showinfo("Update Successful","Vehicle updated successfully.")
            self.clear()
            self._display(self._filtered())
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Update Error",str(e))
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while updating the vehicle.")

    def delete(self):
        if not self.selected_registration:
            messagebox.showwarning("No Selection","Click a vehicle row first.")
            return
        if not messagebox.askyesno("Confirm Deletion",f"Delete {self.selected_registration}?"):
            return

        try:
            self.vehicle.delete_vehicle(self.selected_registration)
            messagebox.showinfo("Deletion Successful","Vehicle deleted successfully.")
            self.clear()
            self._display(self._filtered())
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Deletion Error",str(e))
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while deleting the vehicle.")