
class ReturnController:

    def __init__(self, return_model):
        self.return_model = return_model

    def get_active_rentals(self):
        return self.return_model.get_active_rentals()

    def get_completed_rentals(self):
        return self.return_model.get_completed_rentals()

    def process_return(self, registration, actual_return_date):
        return self.return_model.process_return(
            registration,
            actual_return_date
        )
