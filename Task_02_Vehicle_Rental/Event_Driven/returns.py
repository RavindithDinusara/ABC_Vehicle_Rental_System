from datetime import datetime
import math
import tkinter as tk
from tkinter import messagebox
from tk_helpers import *

# LINEAR SEARCH HELPERS
def linear_search_exact(data, search_key, search_value):
    # Find all records where search_key equals search_value.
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
    # Find records where any field contains the search value.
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

# RETURN DOMAIN
class Return:
    # Process vehicle returns and calculate late fees.
    def __init__(self, rental, vehicle, settings):
        self.rental = rental
        self.vehicle = vehicle
        self.settings = settings

    def get_active_rentals(self):
        return self.rental.get_active_rentals()

    def get_completed_rentals(self):
        return self.rental.get_completed_rentals()

    def process_return(self, registration, actual_return_date):
        registration = str(registration).strip().upper()

        if not registration:
            raise ValueError("Vehicle registration is required.")
        # Find an active rental for this vehicle.
        candidates = linear_search_exact(self.rental.rentals,"registration_number",registration)
        rental = None

        for item in candidates:
            if item.get("status") == "Rented":
                rental = item
                break
        if rental is None:
            raise ValueError("No active rental found for this vehicle.")

        # Find the associated vehicle before changing records.
        vehicle = self.vehicle.find_by_registration(registration)
        if vehicle is None:
            raise ValueError("Vehicle record not found.")
        # Validate rental and return dates.
        try:
            actual = datetime.strptime(actual_return_date, "%Y-%m-%d").date()

            rental_date = datetime.strptime(rental["rental_date"], "%Y-%m-%d").date()

            expected_date = datetime.strptime(rental["expected_return_date"], "%Y-%m-%d").date()

        except (TypeError, ValueError, KeyError) as e:
            raise ValueError("Invalid rental or return date.") from e

        if actual < rental_date:
            raise ValueError("Return date cannot be before rental date.")

        # Validate the original rental fee.
        try:
            rental_fee = float(rental["rental_fee"])

        except (TypeError, ValueError, KeyError) as e:
            raise ValueError("The rental fee is invalid.") from e

        if not math.isfinite(rental_fee) or rental_fee < 0:
            raise ValueError("The rental fee must be a valid non-negative amount.")

        # Calculate late days and late fee.
        late_days = max(0, (actual - expected_date).days)

        try:
            daily_late_fee = float(self.settings.get_late_fee())
        except (TypeError, ValueError) as e:
            raise ValueError("The configured late fee is invalid.") from e

        if (not math.isfinite(daily_late_fee) or daily_late_fee < 0):
            raise ValueError("The configured late fee must be a valid ""non-negative amount.")

        late_fee = late_days * daily_late_fee

        if not math.isfinite(late_fee):
            raise ValueError("Calculated late fee is outside the supported range.")

        total_fee = rental_fee + late_fee

        if not math.isfinite(total_fee):
            raise ValueError("Calculated total fee is outside the supported range.")

        # Preserve the original records for rollback.
        original_rental = dict(rental)
        original_vehicle = dict(vehicle)
        # Update rental record.
        rental["actual_return_date"] = actual.isoformat()
        rental["late_days"] = late_days
        rental["late_fee"] = late_fee
        rental["total_fee"] = total_fee
        rental["status"] = "Returned"
        # Update vehicle record.
        vehicle.update({"status": "Available","rented_by": None,"rental_date": None,"expected_return_date": None,"estimated_rental_fee": 0.00})

        try:
            self.vehicle.save()
            self.rental.db.save_rentals(self.rental.rentals)

        except Exception as save_error:
            # Restore both in-memory records.
            rental.clear()
            rental.update(original_rental)
            vehicle.clear()
            vehicle.update(original_vehicle)

            # Attempt to restore persisted data.
            try:
                self.vehicle.save()
                self.rental.db.save_rentals(self.rental.rentals)

            except Exception as rollback_error:
                raise RuntimeError("Return saving failed and automatic rollback was incomplete") from rollback_error
            raise RuntimeError("Vehicle return could not be saved. ""The operation was rolled back.") from save_error
        return rental

# RETURN PAGE
class ReturnPage:
    # Provide the Tkinter page for vehicle returns.
    def __init__(self, parent, returns, settings):
        self.parent = parent
        self.returns = returns
        self.settings = settings
        self.selected_rental = None
        self._build()
        self._load_active()
        self._load_completed()
    def _build(self):
        widgets = build_return_page(self.parent,self._on_search,lambda event: self._update_preview(),self.process_return)
        self.search_entry = widgets["search_entry"]
        self.search_results = widgets["search_results"]
        self.details_label = widgets["details_label"]
        self.actual_return = widgets["actual_return"]
        self.preview_label = widgets["preview_label"]
        self.process_button = widgets["process_button"]
        self.active_table = widgets["active_table"]
        self.completed_table = widgets["completed_table"]

    def _on_search(self, event=None):
        keyword = self.search_entry.get().strip()
        if not keyword:
            clear_children(self.search_results)
            return
        active = self.returns.get_active_rentals()
        matches = linear_search_any_field(active,["registration_number","vehicle_model","customer_name","customer_id"],keyword)
        display_return_search_results(self.search_results,matches,self._select_rental)

    def _select_rental(self, rental):
        self.selected_rental = rental

        try:
            daily_rate = float(rental.get("daily_rate", 0))
            rental_fee = float(rental.get("rental_fee", 0))

            if (not math.isfinite(daily_rate)or not math.isfinite(rental_fee)):
                raise ValueError
            rate_text = f"LKR {daily_rate:,.2f}"
            fee_text = f"LKR {rental_fee:,.2f}"
        except (TypeError, ValueError):
            rate_text = "Invalid"
            fee_text = "Invalid"

        self.details_label.configure(
            text=(
                f"Vehicle: {rental.get('vehicle_model', '')}\n"
                f"Registration: {rental.get('registration_number', '')}\n"
                f"Customer: {rental.get('customer_name', '')} "
                f"({rental.get('customer_id', '')})\n"
                f"Rental Date: {rental.get('rental_date', '')}\n"
                f"Expected Return: "
                f"{rental.get('expected_return_date', '')}\n"
                f"Daily Rate: {rate_text}\n"
                f"Original Fee: {fee_text}"
            ),
            fg=FG_DARK
        )
        self.process_button.configure(state="normal")
        self._update_preview()

    def _update_preview(self):
        if not self.selected_rental:
            return
        try:
            actual = datetime.strptime(self.actual_return.get().strip(),"%Y-%m-%d").date()
            expected = datetime.strptime(self.selected_rental["expected_return_date"],"%Y-%m-%d").date()
            rental_date = datetime.strptime(self.selected_rental["rental_date"],"%Y-%m-%d").date()
            rental_fee = float(self.selected_rental.get("rental_fee", 0))
            daily_late_fee = float(self.settings.get_late_fee())

            if actual < rental_date:
                self.preview_label.configure(text="Invalid return date: before rental date.")
                return

            if (
                not math.isfinite(rental_fee)
                or rental_fee < 0
                or not math.isfinite(daily_late_fee)
                or daily_late_fee < 0
            ):
                raise ValueError

            late_days = max(0, (actual - expected).days)
            late_fee = late_days * daily_late_fee
            total = rental_fee + late_fee

            if (not math.isfinite(late_fee)or not math.isfinite(total)):
                raise ValueError

            self.preview_label.configure(
                text=(
                    f"Late Days: {late_days}     |     "
                    f"Late Fee: LKR {late_fee:,.2f}     |     "
                    f"Total: LKR {total:,.2f}"
                )
            )
        except (ValueError, KeyError, TypeError):
            self.preview_label.configure(text="Enter a valid return date using YYYY-MM-DD.")

    def process_return(self):
        if not self.selected_rental:
            messagebox.showwarning("No Rental","Select an active rental first.")
            return

        date_str = self.actual_return.get().strip()

        if not messagebox.askyesno(
            "Confirm Vehicle Return",
            f"Return {self.selected_rental.get('vehicle_model', '')} "
            f"({self.selected_rental.get('registration_number', '')})?"
        ):
            return
        try:
            result = self.returns.process_return(self.selected_rental["registration_number"],date_str)
            messagebox.showinfo(
                "Return Completed",
                f"Registration: {result['registration_number']}\n"
                f"Late Days: {result['late_days']}\n"
                f"Late Fee: LKR {result['late_fee']:,.2f}\n"
                f"Total: LKR {result['total_fee']:,.2f}"
            )
            self.selected_rental = None
            self.details_label.configure(text="Search and select an active rental.",fg=FG_LIGHT)
            self.preview_label.configure(text="Fee preview appears after selecting a rental.")
            self.process_button.configure(state="disabled")
            self._load_active()
            self._load_completed()
            self._on_search()
            
        except (ValueError, RuntimeError, KeyError, TypeError) as e:
            messagebox.showerror("Return Error", str(e))
        except Exception:
            messagebox.showerror("System Error","An unexpected error occurred while processing the return.")

    def _load_active(self):
        display_active_return_records(self.active_table,self.returns.get_active_rentals())

    def _load_completed(self):
        display_completed_return_records(self.completed_table,self.returns.get_completed_rentals())