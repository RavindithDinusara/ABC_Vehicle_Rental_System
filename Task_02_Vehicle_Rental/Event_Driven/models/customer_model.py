
import re
from database.json_database import JSONDatabase


class CustomerModel:

    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.customers = self.db.load_customers()

    def get_all(self):
        return self.customers

    def generate_customer_id(self):
        highest_id = 0

        for customer in self.customers:
            customer_id = str(customer.get("customer_id", ""))

            match = re.fullmatch(
                r"C(\d+)",
                customer_id,
                re.IGNORECASE
            )

            if match:
                highest_id = max(highest_id, int(match.group(1)))

        return f"C{highest_id + 1:06d}"

    def validate_customer_details(
        self,
        customer_name,
        phone,
        exclude_customer_id=None
    ):
        customer_name = customer_name.strip().casefold()
        phone = phone.strip().casefold()

        if not customer_name or not phone:
            raise ValueError(
                "Customer name and phone number are required."
            )

        for customer in self.customers:

            existing_id = str(
                customer.get("customer_id", "")
            ).casefold()

            if (
                exclude_customer_id is not None
                and existing_id == str(
                    exclude_customer_id
                ).strip().casefold()
            ):
                continue

            existing_name = str(
                customer.get("customer_name", "")
            ).strip().casefold()

            existing_phone = str(
                customer.get("phone", "")
            ).strip().casefold()

            if existing_name == customer_name:
                raise ValueError(
                    "A customer with this name already exists."
                )

            if existing_phone == phone:
                raise ValueError(
                    "A customer with this phone number already exists."
                )

    def register_customer(self, customer):

        customer_name = str(
            customer.get("customer_name", "")
        ).strip()

        phone = str(
            customer.get("phone", "")
        ).strip()

        self.validate_customer_details(
            customer_name,
            phone
        )

        record = {
            "customer_id": self.generate_customer_id(),
            "customer_name": customer_name,
            "phone": phone
        }

        self.customers.append(record)
        self.db.save_customers(self.customers)

        return record

    def find_by_id(self, customer_id):

        target = str(customer_id).strip().casefold()

        return next(
            (
                customer
                for customer in self.customers
                if str(
                    customer.get("customer_id", "")
                ).casefold() == target
            ),
            None
        )

    def update_customer(self, customer_id, customer_data):

        customer = self.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        customer_name = str(
            customer_data.get("customer_name", "")
        ).strip()

        phone = str(
            customer_data.get("phone", "")
        ).strip()

        self.validate_customer_details(
            customer_name,
            phone,
            exclude_customer_id=customer_id
        )

        customer["customer_name"] = customer_name
        customer["phone"] = phone

        self.db.save_customers(self.customers)

        return customer

    def delete_customer(self, customer_id):

        customer = self.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        self.customers.remove(customer)
        self.db.save_customers(self.customers)

        return customer

    def search(self, keyword):

        keyword = str(keyword).strip().casefold()

        if not keyword:
            return self.get_all()

        return [
            customer
            for customer in self.customers
            if keyword in str(
                customer.get("customer_id", "")
            ).casefold()
            or keyword in str(
                customer.get("customer_name", "")
            ).casefold()
            or keyword in str(
                customer.get("phone", "")
            ).casefold()
        ]
