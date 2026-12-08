
class SettingsController:

    def __init__(self, settings_model):
        self.settings_model = settings_model

    def get_settings(self):
        return self.settings_model.settings

    def get_late_fee(self):
        return self.settings_model.get_late_fee()

    def update_late_fee(self, amount):
        return self.settings_model.update_late_fee(amount)
