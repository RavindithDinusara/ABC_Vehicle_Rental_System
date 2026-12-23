import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import math
from database.json_database import JSONDatabase
from tk_helpers import *

class Rental:
    # Manage rental records and their business rules.
    def __init__(self, database=None, vehicle=None, customer=None):
        self.db = database or JSONDatabase()
        self.vehicle = vehicle
        self.customer = customer
        self.rentals = self.db.load_rentals()

    def get_all(self):
        return self.rentals

    def get_active_rentals(self):
        return [r for r in self.rentals if isinstance(r, dict) and r.get("status") == "Rented"]

    def get_completed_rentals(self):
        return [r for r in self.rentals if isinstance(r, dict) and r.get("status") == "Returned"]

    def _generate_rental_id(self):
        # Generate the next unused rental ID.
        existing_ids = {str(item.get("rental_id", "")).strip().upper() for item in self.rentals if isinstance(item, dict)}

        number = 1
        while f"R{number:05d}" in existing_ids:
            number += 1
        return f"R{number:05d}"

    @staticmethod
    def _parse_date(value):
        # Validate and normalize a date.
        if not isinstance(value, str):
            raise ValueError("Dates must use YYYY-MM-DD format.")
        try:
            return datetime.strptime(value.strip(), "%Y-%m-%d").date()
        except ValueError as e:
            raise ValueError("Dates must use YYYY-MM-DD format.") from e

    def create_rental(self, customer_id, registration,rental_date, expected_return_date):
        # Check required object connections.
        if self.customer is None or self.vehicle is None:
            raise RuntimeError("Required objects are not connected.")

        # Find and validate the customer.
        customer = self.customer.find_by_id(customer_id)
        if not isinstance(customer, dict):
            raise ValueError("Customer not found.")

        # Find and validate the vehicle.
        vehicle = self.vehicle.find_by_registration(registration)
        if not isinstance(vehicle, dict):
            raise ValueError("Vehicle not found.")
        if vehicle.get("status") != "Available":
            raise ValueError("Vehicle is not available.")

        # Validate rental dates.
        start = self._parse_date(rental_date)
        end = self._parse_date(expected_return_date)
        if end < start:
            raise ValueError("Return date cannot be before rental date.")

        # Validate required customer information.
        required_customer_fields = ("customer_id", "customer_name")
        if any(not customer.get(field) for field in required_customer_fields):
            raise ValueError("Customer information is incomplete.")

        # Validate required vehicle information.
        required_vehicle_fields = ("registration_number", "vehicle_model")
        if any(not vehicle.get(field) for field in required_vehicle_fields):
            raise ValueError("Vehicle information is incomplete.")

        # Validate the daily rental rate.
        try:
            daily_rate = float(vehicle["daily_rate"])
        except (KeyError, TypeError, ValueError) as e:
            raise ValueError("Vehicle has an invalid daily rental rate.") from e

        if not math.isfinite(daily_rate) or daily_rate <= 0:
            raise ValueError("Vehicle daily rental rate must be a valid ""amount greater than zero.")

        # Calculate rental duration and fee.
        days = max(1, (end - start).days)
        fee = daily_rate * days
        if not math.isfinite(fee):
            raise ValueError("Calculated rental fee is outside the supported range.")

        # Use normalized date strings.
        rental_date = start.isoformat()
        expected_return_date = end.isoformat()

        # Create the rental record.
        rental = {
            "rental_id": self._generate_rental_id(),
            "customer_id": customer["customer_id"],
            "customer_name": customer["customer_name"],
            "registration_number": vehicle["registration_number"],
            "vehicle_model": vehicle["vehicle_model"],
            "daily_rate": daily_rate,
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "actual_return_date": None,
            "rental_days": days,
            "rental_fee": fee,
            "late_days": 0,
            "late_fee": 0.0,
            "total_fee": fee,
            "status": "Rented"
        }
        # Keep a copy of the original vehicle record.
        original_vehicle = dict(vehicle)

        # Update vehicle rental information.
        vehicle.update({
            "status": "Rented",
            "rented_by": customer["customer_id"],
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "estimated_rental_fee": fee
        })
        self.rentals.append(rental)

        # Save both updated records.
        try:
            self.vehicle.save()
            self.db.save_rentals(self.rentals)
        except Exception as save_error:
            # Restore the in-memory vehicle record.
            vehicle.clear()
            vehicle.update(original_vehicle)

            # Remove the unsaved rental record.
            if rental in self.rentals:
                self.rentals.remove(rental)
            # Attempt to restore the persisted data.
            try:
                self.vehicle.save()
                self.db.save_rentals(self.rentals)
            except Exception as rollback_error:
                raise RuntimeError("Rental saving failed") from rollback_error

            raise RuntimeError("Rental could not be saved. ""The operation was rolled back.") from save_error
        return rental

class RentalPage:
    # Provide the Tkinter page for creating rentals.
    def __init__(self, parent, customer, vehicle, rental):
        self.parent = parent
        self.customer = customer
        self.vehicle = vehicle
        self.rental = rental
        self.selected_customer = None
        self.selected_vehicle = None
        self._build()
        self._load_active()

    def _build(self):
        widgets = build_rental_page(self.parent,self._on_customer_search,self._on_vehicle_search,self.create_rental,self.clear_selection)

        self.customer_search = widgets["customer_search"]
        self.customer_results = widgets["customer_results"]
        self.customer_details = widgets["customer_details"]
        self.vehicle_search = widgets["vehicle_search"]
        self.vehicle_results = widgets["vehicle_results"]
        self.vehicle_details = widgets["vehicle_details"]
        self.rental_date = widgets["rental_date"]
        self.expected_return = widgets["expected_return"]
        self.rental_count = widgets["rental_count"]
        self.rows_frame = widgets["rows_frame"]

    # Customer search events.
    def _on_customer_search(self, event=None):
        self.selected_customer = None
        self.customer_details.configure(text="No customer selected.",fg=FG_LIGHT)

        keyword = self.customer_search.get().strip()

        if not keyword:
            clear_children(self.customer_results)
            return
        matches = self.customer.search(keyword)
        display_rental_search_results(self.customer_results,matches,self._select_customer, customer=True)

    # Vehicle search events.
    def _on_vehicle_search(self, event=None):
        self.selected_vehicle = None
        self.vehicle_details.configure(text="No vehicle selected.",fg=FG_LIGHT)

        keyword = self.vehicle_search.get().strip()

        if not keyword:
            clear_children(self.vehicle_results)
            return
        matches = self.vehicle.search(keyword, available_only=True)
        display_rental_search_results(self.vehicle_results,matches,self._select_vehicle,customer=False)

    def _select_customer(self, customer):
        self.selected_customer = customer
        self.customer_details.configure(
            text=(
                f'CUSTOMER: {customer.get("customer_name", "")}\n'
                f'ID: {customer.get("customer_id", "")}\n'
                f'PHONE: {customer.get("phone", "")}'
            ),
            fg=STATUS_AVAILABLE
        )

    def _select_vehicle(self, vehicle):
        self.selected_vehicle = vehicle

        try:
            rate = float(vehicle.get("daily_rate", 0))
            if not math.isfinite(rate):
                raise ValueError
            rate_text = f"LKR {rate:,.2f}/day"
        except (TypeError, ValueError):
            rate_text = "Invalid daily rate"
        self.vehicle_details.configure(
            text=(
                f'VEHICLE: {vehicle.get("vehicle_model", "")}\n'
                f'REGISTRATION: {vehicle.get("registration_number", "")}\n'
                f'TYPE: {vehicle.get("vehicle_type", "")}\n'
                f'RATE: {rate_text}'
            ),
            fg=STATUS_AVAILABLE
        )

    def clear_selection(self):
        self.selected_customer = None
        self.selected_vehicle = None
        self.customer_search.delete(0, "end")
        self.vehicle_search.delete(0, "end")
        clear_children(self.customer_results)
        clear_children(self.vehicle_results)
        self.customer_details.configure(text="No customer selected.",fg=FG_LIGHT)
        self.vehicle_details.configure(text="No vehicle selected.",fg=FG_LIGHT)

    def create_rental(self):
        if not self.selected_customer:
            messagebox.showwarning("Customer Required","Select a customer first.")
            return
        if not self.selected_vehicle:
            messagebox.showwarning("Vehicle Required","Select a vehicle first.")
            return
        if not messagebox.askyesno("Confirm Vehicle Rent",
            f"Rent '{self.selected_vehicle['vehicle_model']}' "
            f"to {self.selected_customer['customer_name']}?"
        ):
            return

        try:
            rental = self.rental.create_rental(
                self.selected_customer["customer_id"],
                self.selected_vehicle["registration_number"],
                self.rental_date.get().strip(),
                self.expected_return.get().strip()
            )
            messagebox.showinfo(
                "Rental Successful",
                f'Vehicle: {rental["vehicle_model"]}\n'
                f'Customer: {rental["customer_name"]}\n'
                f'Days: {rental["rental_days"]}\n'
                f'Fee: LKR {rental["rental_fee"]:,.2f}'
            )
            self.clear_selection()
            self._load_active()

        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Rental Error", str(e))
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while creating the rental.")

    def _load_active(self):
        rentals = self.rental.get_active_rentals()
        self.rental_count.configure(text=f"{len(rentals)} active rentals")
        display_active_rental_rows(self.rows_frame, rentals)