from database import Database
from inputs import Inputs
from service.electrical_design_calulations import electrical_design_calculations_service


class energy_values_service:
    def __init__(self):
        self.db = Database()
        self.target_value = 0
        self.energy_per_mass = 0
        self.energy_per_cost = 0
        self.energy_per_volume = 0
        self.energy = 0

    def get_energy_value(self, electrical_inputs, design_calculations):
        self.energy = round(electrical_inputs['inductance']*1e-6 * electrical_inputs['short_term_peak_current']* electrical_inputs['irms'], 2)
        self.energy_per_volume = round(self.energy/(design_calculations['length_without_clamps']* design_calculations['breadth_without_clamps']* design_calculations['height_without_clamps'])*1e6, 2)
        self.energy_per_cost = round(self.energy/design_calculations['cost_without_clamps']*1e3, 2)
        self.energy_per_mass = round(self.energy/design_calculations['mass_without_clamps'], 2)
        self.target_value = round(self.energy_per_volume * self.energy_per_cost * self.energy_per_mass, 2)
        print("Energy  ", self.energy)
        print("Energy per volume is: {}".format(self.energy_per_volume))
        print("Energy per cost is: {}".format(self.energy_per_cost))
        print("Energy per mass is: {}".format(self.energy_per_mass))
        print("Target value is: {}".format(self.target_value))

    def get_energy_values_dict(self, electrical_inputs, design_calculations):
        energy_values_output = energy_values_service()
        energy_values_output.get_energy_value(electrical_inputs, design_calculations)
        energy_values_output = energy_values_output.__dict__
        return energy_values_output


if __name__ == "__main__":
    f = Inputs()
    electrical_inputs = f.electrical_inputs()
    thermal_inputs = f.thermal_inputs()
    variable_inputs = f.variable_inputs()
    insulation_values = f.insulation_values()

    f1 = electrical_design_calculations_service()
    design_calculations = f1.design_calculations(electrical_inputs, variable_inputs, insulation_values)

    f2 = energy_values_service()
    f2.get_energy_values_dict(electrical_inputs, design_calculations)