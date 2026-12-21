class CustomerController:
    # Initialize the customer model and optional rental controller.
    def __init__(self, customer_model, rental_controller=None):
        self.customer_model = customer_model
        self.rental_controller = rental_controller
    # Register a new customer through the customer model.
    def register_customer(self, customer_data):
        return self.customer_model.register_customer(customer_data)
    # Retrieve all registered customers.
    def get_all_customers(self):
        return self.customer_model.get_all()
    # Search customers using a keyword.
    def search_customers(self, keyword):
        return self.customer_model.search(keyword)
    # Retrieve a customer using their unique ID.
    def get_customer(self, customer_id):
        customer = self.customer_model.find_by_id(customer_id)
        if not customer:
            raise ValueError("Customer not found.")
        return customer
    # Update the details of an existing customer.
    def update_customer(self, customer_id, customer_data):
        return self.customer_model.update_customer(customer_id,customer_data)
    # Prevent deleting customers who have rental records.
    def delete_customer(self, customer_id):
        # Check existing rental records before deleting the customer.
        if self.rental_controller:
            rentals = self.rental_controller.get_all_rentals()
            for rental in rentals:
                # Compare customer IDs without considering letter case.
                if (
                    str(rental.get("customer_id", "")).casefold()
                    == str(customer_id).casefold()
                ):
                    raise ValueError(
                        "This customer cannot be deleted because "
                        "rental records are associated with them."
                    )
        return self.customer_model.delete_customer(customer_id)