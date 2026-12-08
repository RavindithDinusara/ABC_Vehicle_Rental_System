
from database.json_database import JSONDatabase

# Models
from models.customer_model import CustomerModel
from models.vehicle_model import VehicleModel
from models.rental_model import RentalModel
from models.settings_model import SettingsModel
from models.return_model import ReturnModel
from models.income_model import IncomeModel

# Controllers
from controllers.customer_controller import CustomerController
from controllers.vehicle_controller import VehicleController
from controllers.rental_controller import RentalController
from controllers.return_controller import ReturnController
from controllers.settings_controller import SettingsController
from controllers.income_controller import IncomeController

# Views
from views.main_view import MainView
from views.dashboard_view import DashboardView
from views.customer_view import CustomerView
from views.vehicle_view import VehicleView
from views.rental_view import RentalView
from views.return_view import ReturnView
from views.settings_view import SettingsView
from views.income_view import IncomeView

# PDF Generator
from utils.income_pdf_generator import IncomePDFGenerator


def create_rental_page(
    parent,
    customer_controller,
    vehicle_controller,
    rental_controller
):
    view = RentalView(
        parent,
        customer_controller,
        vehicle_controller,
        rental_controller
    )

    view.build_schedule_section()


def main():

    # Initialize JSON database
    database = JSONDatabase()

    # Initialize models
    customer_model = CustomerModel(database)
    vehicle_model = VehicleModel(database)

    rental_model = RentalModel(
        database,
        vehicle_model
    )

    settings_model = SettingsModel(database)

    return_model = ReturnModel(
        rental_model,
        vehicle_model,
        settings_model
    )

    income_model = IncomeModel(database)

    # Initialize controllers
    rental_controller = RentalController(
        customer_model,
        vehicle_model,
        rental_model
    )

    # Connect rental controller to vehicle controller
    vehicle_controller = VehicleController(
        vehicle_model,
        rental_controller
    )

    # Connect rental controller to customer controller
    customer_controller = CustomerController(
        customer_model,
        rental_controller
    )

    return_controller = ReturnController(
        return_model
    )

    settings_controller = SettingsController(
        settings_model
    )

    income_controller = IncomeController(
        income_model
    )

    # Initialize PDF generator
    pdf_generator = IncomePDFGenerator()

    # Initialize main application
    app = MainView()

    # Dashboard
    app.pages["dashboard"] = lambda parent: DashboardView(
        parent,
        customer_controller,
        vehicle_controller,
        rental_controller
    )

    # Customers
    app.pages["customers"] = lambda parent: CustomerView(
        parent,
        customer_controller
    )

    # Vehicles
    app.pages["vehicles"] = lambda parent: VehicleView(
        parent,
        vehicle_controller
    )

    # Rentals
    app.pages["rentals"] = lambda parent: create_rental_page(
        parent,
        customer_controller,
        vehicle_controller,
        rental_controller
    )

    # Returns
    app.pages["returns"] = lambda parent: ReturnView(
        parent,
        return_controller,
        vehicle_controller,
        settings_controller
    )

    # Income & Reports
    app.pages["income"] = lambda parent: IncomeView(
        parent,
        income_controller,
        pdf_generator
    )

    # Settings
    app.pages["settings"] = lambda parent: SettingsView(
        parent,
        settings_controller
    )

    # Display dashboard
    app.show_page("dashboard")

    # Start application
    app.mainloop()


if __name__ == "__main__":
    main()
