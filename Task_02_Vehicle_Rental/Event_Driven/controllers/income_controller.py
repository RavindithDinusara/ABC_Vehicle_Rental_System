
class IncomeController:

    def __init__(self, income_model):
        self.income_model = income_model

    def generate_income_report(self, from_date, to_date):

        if not from_date or not to_date:
            raise ValueError(
                "Please select both From Date and To Date."
            )

        report = self.income_model.get_income_report(
            from_date,
            to_date
        )

        return report
