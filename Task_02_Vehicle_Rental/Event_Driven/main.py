from database.json_database import JSONDatabase
from customer import Customer, CustomerPage
from vehicle import Vehicle, VehiclePage
from rental import Rental, RentalPage
from returns import Return, ReturnPage
from income import Income, IncomePage
from settings import Settings, SettingsPage
from dashboard import DashboardPage
from window import Window
from utils.income_pdf_generator import IncomePDFGenerator

def main():
    # One shared JSON database instance for the whole app
    database = JSONDatabase()

    # Build the data objects
    customer = Customer(database)
    vehicle = Vehicle(database)
    settings = Settings(database)
    rental = Rental(database, vehicle, customer)
    returns = Return(rental, vehicle, settings)
    income = Income(database)

    # Wire rental references so delete-safety checks work
    customer.rental = rental
    vehicle.rental = rental

    pdf_generator = IncomePDFGenerator()
    app = Window()

    # Register page builders keyed by page id
    app.pages["dashboard"] = lambda parent: DashboardPage(parent, customer, vehicle, rental)
    app.pages["customers"] = lambda parent: CustomerPage(parent, customer)
    app.pages["vehicles"] = lambda parent: VehiclePage(parent, vehicle)
    app.pages["rentals"] = lambda parent: RentalPage(parent, customer, vehicle, rental)
    app.pages["returns"] = lambda parent: ReturnPage(parent, returns, settings)
    app.pages["income"] = lambda parent: IncomePage(parent, income, pdf_generator)
    app.pages["settings"] = lambda parent: SettingsPage(parent, settings)

    app.show_page("dashboard")
    app.mainloop()

# entry point
if __name__ == "__main__":
    main()