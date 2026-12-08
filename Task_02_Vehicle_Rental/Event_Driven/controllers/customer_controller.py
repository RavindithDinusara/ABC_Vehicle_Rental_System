
class CustomerController:

    def __init__(self, customer_model, rental_controller=None):
        self.customer_model = customer_model
        self.rental_controller = rental_controller

    def register_customer(self, customer_data):
        return self.customer_model.register_customer(customer_data)

    def get_all_customers(self):
        return self.customer_model.get_all()

    def search_customers(self, keyword):
        return self.customer_model.search(keyword)

    def get_customer(self, customer_id):
        customer = self.customer_model.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        return customer

    def update_customer(self, customer_id, customer_data):
        return self.customer_model.update_customer(
            customer_id,
            customer_data
        )

    def delete_customer(self, customer_id):
        """Prevent deleting customers who have rental records."""

        if self.rental_controller:
            rentals = self.rental_controller.get_all_rentals()

            for rental in rentals:
                if (
                    str(rental.get("customer_id", "")).casefold()
                    == str(customer_id).casefold()
                ):
                    raise ValueError(
                        "This customer cannot be deleted because "
                        "rental records are associated with them."
                    )

        return self.customer_model.delete_customer(customer_id)
