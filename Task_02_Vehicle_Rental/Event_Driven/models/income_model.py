
from datetime import datetime
from database.json_database import JSONDatabase


class IncomeModel:

    def __init__(self, database=None):
        self.db = database or JSONDatabase()

    def get_income_report(self, from_date, to_date):

        try:
            start_date = datetime.strptime(
                from_date, "%Y-%m-%d"
            ).date()

            end_date = datetime.strptime(
                to_date, "%Y-%m-%d"
            ).date()

        except ValueError as error:
            raise ValueError(
                "Please enter valid dates in YYYY-MM-DD format."
            ) from error

        if start_date > end_date:
            raise ValueError(
                "From date cannot be later than To date."
            )

        rentals = self.db.load_rentals()

        transactions = []

        total_rental_income = 0.0
        total_late_fee = 0.0

        for rental in rentals:

            # Only completed rentals count as received income
            if rental.get("status") != "Returned":
                continue

            actual_return_date = rental.get("actual_return_date")

            if not actual_return_date:
                continue

            try:
                return_date = datetime.strptime(
                    actual_return_date, "%Y-%m-%d"
                ).date()
            except ValueError:
                continue

            # Include both selected dates
            if not start_date <= return_date <= end_date:
                continue

            rental_income = float(
                rental.get("rental_fee", 0.0)
            )

            late_fee = float(
                rental.get("late_fee", 0.0)
            )

            total_income = rental_income + late_fee

            transaction = {
                "rental_id": rental.get("rental_id", ""),
                "customer_id": rental.get("customer_id", ""),
                "customer_name": rental.get("customer_name", ""),
                "registration_number": rental.get(
                    "registration_number", ""
                ),
                "vehicle_model": rental.get("vehicle_model", ""),
                "rental_date": rental.get("rental_date", ""),
                "actual_return_date": actual_return_date,
                "rental_income": rental_income,
                "late_fee": late_fee,
                "total_income": total_income
            }

            transactions.append(transaction)

            total_rental_income += rental_income
            total_late_fee += late_fee

        transactions.sort(
            key=lambda item: item["actual_return_date"]
        )

        return {
            "from_date": from_date,
            "to_date": to_date,
            "transactions": transactions,
            "total_transactions": len(transactions),
            "total_rental_income": total_rental_income,
            "total_late_fee": total_late_fee,
            "total_income": (
                total_rental_income + total_late_fee
            )
        }
