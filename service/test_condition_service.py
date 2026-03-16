

from database import Database
from service.thermal_analysis_service import ThermalAnalysisService


class test_condition_service():
    def __init__(self):
        self.db = Database()
        self.thermal_dissipation = 0
        self.final_condition = 0
        self.thermal_design = 0
        self.aspect_ratio = 0
        self.window_height = 0
        self.window_width = 0
        self.max_flux_density = 0

    def get_test_condition(self,design_calculations,thermal_analysis):
        self.max_flux_density = 1 if design_calculations['allowed_flux_density'] > design_calculations['Bmax'] else 0
        self.window_height = 1 if design_calculations['c_mm'] >= design_calculations['window_fitment_height_side'] else 0
        self.window_width = 1 if design_calculations['d_mm'] >= design_calculations['window_fitment_width_side'] else 0
        self.aspect_ratio = 0 if design_calculations['overall_conductor_thinckness']/design_calculations['overall_conductor_width'] > 4.31 else 1
        self.thermal_design = 1
        self.thermal_dissipation = 1 if design_calculations['total_heat_transfer_C_and_R'] >= design_calculations['dc_coil_loss_150c'] else 0
        self.final_condition = 1 if (self.max_flux_density == 1 and self.window_height == 1 and self.window_width == 1 and self.aspect_ratio == 1 and self.thermal_design == 1) else 0


def get_test_condition_service_dict(electrical_design_calculations, without_ac_thermal_output):
    test_condition_output = test_condition_service()
    test_condition_output.get_test_condition(electrical_design_calculations, without_ac_thermal_output)
    test_condition_output = test_condition_output.__dict__
    return test_condition_output


