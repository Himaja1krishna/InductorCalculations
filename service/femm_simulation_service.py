import math
import os
import subprocess

from database import Database
from inputs import Inputs
from service.electrical_design_calulations import electrical_design_calculations_service


class femm_simulation_service():
    def __init__(self):
        self.db = Database()
        self.femm_loss = 0
        self.inductance = 0
        self.airgap = 0
        self.total_coil_loss = 0

    def get_femm_results_dc(self, electrical_inputs, variable_inputs, femm_inputs, ac_or_dc):
        new_airgap =0
        while 1:
            f = electrical_inputs['frequency']

            coreType = 0 if variable_inputs['core_type'] == "core type" else 1
            parallel = 1 if variable_inputs['series_parallel'] == "series" else 2
            Turns = femm_inputs['turns']* parallel
            a = femm_inputs['a_mm']
            b = femm_inputs['b_mm']
            c = femm_inputs['c_mm']
            d = femm_inputs['d_mm']
            e = femm_inputs['e_mm']
            if new_airgap == 0:
                g = femm_inputs['airgap_limb_location']
            else:
                g = new_airgap
            condW = int(femm_inputs['strand_wise_overall_conductor_width'])  # strand_wise_overall_conductor_width
            condT = int(femm_inputs['strand_wise_overall_conductor_thickness'])  # strand_wise_overall_conductor_thickness
            gap_bobbin = electrical_inputs.get('Gap_Between_Bobbin_Core_width_Side', 1)
            gapW = gap_bobbin + femm_inputs['bobbin_plate_thickness']
            gapBcond = electrical_inputs.get('turn_to_turn_gap', 0)
            i1 = electrical_inputs['short_term_peak_current']# electrical_inputs['irms']
            i2 = (electrical_inputs['peak_to_peak_ripple_current'] * 1.414)/1.732
            splits = variable_inputs['split']  # split
            acdc1 = ac_or_dc
            if acdc1 == 1:
                f = 0
            condInparallelw = variable_inputs['condInParallel_w']  # condInParallel_w
            condInparallelt = variable_inputs['condInParallel_t']  # condInParallel_t
            octave_path = r"C:\Program Files\GNU Octave\Octave-10.2.0\mingw64\bin\octave.exe"
            command = [ octave_path, 'C:\\Users\\Himaja\\PycharmProject\\website_working\\simulation_files\\prect.m',
                       str(f),  # argv{1}
                       str(coreType),  # argv{2}
                       str(1),  # argv{3} - parallel (you had this as str(1))
                       str(Turns),  # argv{4}
                       str(a), str(b), str(c), str(d), str(e),  # argv{5-9}
                       str(g),  # argv{10}
                       str(condW), str(condT), str(gapW), str(gapBcond),  # argv{11-14}
                       str(i1), str(0),  # argv{15-16}
                       str(splits),  # argv{17}
                       str(1),  # argv{18} - acdc
                       str(condInparallelt),  # argv{19}
                       str(condInparallelw),  # argv{20}
                       str(electrical_inputs['project_name'] + '.fem')]


            output = subprocess.run(command, capture_output=True, text=True)
            print(output)
            out = output.stdout.split()
            print("out", out)
            values = [value for value in out]
            I = float(values[0])
            V = float(values[1])
            Phi = float(values[2])
            R = V/I

            if acdc1 == 1:
                self.femm_loss = round(I*I*R, 2)
            else:
                self.db = Database()
                connection = self.db.connect()
                cursor = connection.cursor()
                coil_loss_dc = cursor.execute("SELECT femm_loss FROM femm_simulation_values where user_id = %s and project_name = %s", (electrical_inputs['user_id'], electrical_inputs['project_name'],)).fetchone()[0]
                connection.commit()
                self.db.close()
                self.femm_loss = coil_loss_dc + round((I*I*R)/2, 2)


            l = electrical_inputs['inductance'] - (electrical_inputs['inductance'] * 2) / 100
            r = electrical_inputs['inductance'] + (electrical_inputs['inductance'] * 2) / 100
            ind = round((Phi * 1e6) / I, 2) if parallel == 1 else round((Phi * 1e6) / I, 2) / 4
            print('ind', ind)
            self.inductance = ind
            self.airgap = round(new_airgap, 4)
            if l <= ind <= r:
                break

            new_airgap = (g * ind) / electrical_inputs['inductance']
            dc_ac_coil_loss_150c = ((femm_inputs['total_coil_length'] * self.femm_loss) / femm_inputs['length_coil_femm'] if self.femm_loss > 0 else femm_inputs['dc_coil_loss_150c'])
            self.total_coil_loss = 0 if acdc1 == 1 else round(dc_ac_coil_loss_150c, 2)                         #

            print(electrical_inputs['inductance'])
            print("new_airgap", new_airgap)
            if acdc1 == 0:
                break

    # def get_coil_losses(self, electrical_inputs, variable_inputs, femm_inputs, harmonics):
    #     airgap = femm_simulation_repo()
    #     adjusted_airgap = airgap.get_adjusted_airgap(electrical_inputs['user_id'], electrical_inputs['project_name'])
    #
    #     calculations = electrical_design_calculations_service()
    #     design_calculations = calculations.get_design_calculations_dict(electrical_inputs['user_id'],
    #                                                                     electrical_inputs['project_name'])
    #
    #     for i in harmonics:
    #         f = harmonics[i]
    #         i2 = i
    #         g = adjusted_airgap
    #         coreType = 0 if variable_inputs['core_type'] == "core type" else 1
    #         parallel = 1 if variable_inputs['series_parallel'] == "series" else 2
    #         Turns = femm_inputs['turns'] * parallel
    #         a = femm_inputs['a_mm']
    #         b = femm_inputs['b_mm']
    #         c = femm_inputs['c_mm']
    #         d = femm_inputs['d_mm']
    #         e = femm_inputs['e_mm']
    #
    #         condW = int(femm_inputs['strand_wise_overall_conductor_width']) # strand.overall_conductor_thickness
    #         condT = int(femm_inputs['strandWise_overall_conductor_thickness'])  # strand.overall_conductor_thickness
    #         gapW = electrical_inputs['Gap_Between_Bobbin_Core_width_Side'] + femm_inputs['bobbin_plate_thickness']  # gap_Between_Bobbin_Core_width_Side
    #         gapBcond = electrical_inputs['turn_to_turn_gap']
    #         splits = variable_inputs['split']
    #         condInparallelw = variable_inputs['condInParallel_w']  # condInParallelW
    #         condInparallelt = variable_inputs['condInParallel_t']  # condInParallelT
    #
    #         command = ['octave', 'C:\\Users\\mm912989\\PycharmProject\\OopsProject3\\simulation_files\\prect.m',
    #                    str(f), str(coreType), str(1), str(Turns), str(a), str(b), str(c), str(d),str(e), str(g),
    #                    str(condW), str(condT), str(gapW), str(gapBcond), str(0), str(i2), str(splits), str(0),
    #                    str(condInparallelt), str(condInparallelw), str(electrical_inputs['project_name'] +"_"+str(f)+'HZ.fem')]
    #
    #         output = subprocess.run(command, capture_output=True, text=True)
    #         out = output.stdout.split()
    #         values = [value for value in out]
    #
    #         loss = float(values[3]) / (parallel * parallel)
    #
    #         self.femm_loss = self.femm_loss + loss
    #
    #     dc_ac_coil_loss_150c, total_femm_loss = ((design_calculations['total_coil_length'] * self.femm_loss) /
    #                                                  design_calculations['length_coil_femm'] if self.femm_loss > 0 else
    #                                                  design_calculations['dc_coil_loss_150c'], self.femm_loss)
    #
    #     return total_femm_loss, dc_ac_coil_loss_150c
    #
    # def save_adjusted_inductance_and_airgap(self, user_id, project_name):  # 1 usage
    #     electrical_inputs = input_service().get_electrical_inputs_dict(user_id, project_name)
    #     variable_inputs = input_service().get_variable_inputs_dict(user_id, project_name)
    #     femm_inputs = femm_input_repo().get_femm_inputs_dict(user_id, project_name)
    #
    #     femm = femm_simulation_service()
    #     femm.get_femm_results_dc(electrical_inputs, variable_inputs, femm_inputs)
    #     femm = femm._dict_
    #
    #     femm_simulation_output = femm_simulation_repo()
    #     femm_simulation_output.insert_femm_simulation_values(variable_inputs, femm)
    #
    # def get_adjusted_inductance_and_airgap(self, user_id, project_name):  # 1 usage
    #     femm_simulation_values = femm_simulation_repo().get_femm_simulation_details(user_id, project_name)
    #     return femm_simulation_values
    #
    # def save_total_coil_losses(self, user_id, project_name, harmonics):
    #
    #     femm_simulation_service().save_harmonic_data(user_id, project_name, harmonics)
    #
    #     electrical_inputs = input_service().get_electrical_inputs_dict(user_id, project_name)
    #     variable_inputs = input_service().get_variable_inputs_dict(user_id, project_name)
    #     femm_inputs = femm_input_repo().get_femm_inputs_dict(user_id, project_name)
    #
    #     rows = harmonics.strip().split('\n')
    #     data = {}
    #     for row in rows:
    #         cols = row.strip().split('\t')
    #         if len(cols) == 2:
    #             value, item = float(cols[0]), float(cols[1])
    #             if len(data) > 5:
    #                 break
    #             data[item] = value
    #
    #     harmonic_data = dict(sorted(data.items(), key=lambda item: item[0], reverse=True))
    #
    #     femm = femm_simulation_service()
    #     total_femm_loss, total_coil_loss = femm.get_coil_losses(electrical_inputs, variable_inputs, femm_inputs,
    #                                                             harmonic_data)
    #
    #     femm_simulation_output = femm_simulation_repo()
    #     femm_simulation_output.insert_coil_losses(user_id, project_name, total_femm_loss, total_coil_loss)
    #
    #     design_calculations = electrical_design_calculations_service()
    #     design_calculations.insert_loss_details(user_id, project_name, total_coil_loss)
    #
    # def save_harmonic_data(self, user_id, project_name, harmonic_data):  # 3 usages
    #     harmonic_data_save = femm_simulation_repo()
    #     harmonic_data_save.insert_harmonic_data(user_id, project_name, harmonic_data)
    #
    # def get_harmonic_data(self, user_id, project_name):  # 1 usage
    #     data = femm_simulation_repo()
    #     harmonic_data = data.get_harmonic_data(user_id, project_name)
    #     return harmonic_data
    #
    # def get_total_coil_losses(self, user_id, project_name):  # 1 usage
    #     coil_loss_value = femm_simulation_repo().get_coil_loss_details(user_id, project_name)
    #     return coil_loss_value
    #
    # def save_core_loss(self, electrical_inputs, harmonics):
    #
    #     femm_simulation_service().save_harmonic_data(electrical_inputs['user_id'], electrical_inputs['project_name'],
    #                                                  harmonics)
    #
    #     rows = harmonics.strip().split('\n')
    #     data = {}
    #     for row in rows:
    #         cols = row.strip().split('\t')
    #         if len(cols) == 2:
    #             value, item = float(cols[0]), float(cols[1])
    #             if len(data) > 5:
    #                 break
    #             data[item] = value
    #
    #     harmonic_data = dict(sorted(data.items(), key=lambda item: item[0], reverse=True))
    #
    #     calculations = electrical_design_calculations_service()
    #     design_calculations = calculations.get_design_calculations_dict(electrical_inputs['user_id'],
    #                                                                     electrical_inputs['project_name'])
    #
    #     core_loss = 0
    #
    #     for i in harmonic_data:
    #         Bmax = (electrical_inputs['inductance'] * 1e-6 * i) / (
    #                     design_calculations['turns'] * design_calculations['core_area'] * 1e-3)
    #         core_loss += (design_calculations['core_mass_2'] / 1000) * 6.5 * math.pow((data[i] / 1000), 1.51) * math.pow(Bmax, 1.74)
    #
    #     femm_simulation_output = femm_simulation_repo()
    #     femm_simulation_output.insert_core_loss(electrical_inputs['user_id'], electrical_inputs['project_name'],core_loss)
    #
    #     design_calculations = electrical_design_calculations_service()
    #     design_calculations.insert_core_loss(electrical_inputs['user_id'], electrical_inputs['project_name'],core_loss)
    #
    # def get_core_loss(self, user_id, project_name):
    #     data = femm_simulation_repo()
    #     core_loss = data.get_core_loss_details(user_id, project_name)
    #     return core_loss


if __name__ == "__main__":
    f = Inputs()
    electrical_inputs = f.electrical_inputs()
    thermal_inputs = f.thermal_inputs()
    variable_inputs = f.variable_inputs()
    insulation_values = f.insulation_values()

    f1 = electrical_design_calculations_service()
    design_calculations = f1.design_calculations(electrical_inputs, variable_inputs, insulation_values)

    f2 = femm_simulation_service()
    f2.get_femm_results_dc(electrical_inputs, variable_inputs, design_calculations, 1)
