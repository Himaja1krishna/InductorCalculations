import math

from database import Database
from inputs import Inputs


class amporphous_1ph_variable_calculations:
    def __init__(self):
        self.db = Database()
        self.overall_core_width = 0
        self.allowed_max_flux_density = 0
        self.core_stack = 0
        self.core_area = 0
        self.core_mass = 0
        self.core_mass_2 = 0
        self.core_length = 0
        self.window_width = 0
        self.window_height = 0
        self.significance = 0
        self.bobbin_plate_thickness = 0
        self.end_plate_thickness = 0
        self.window_fitment_height_side = 0
        self.window_fitment_width_side = 0
        self.core_cost_per_kg = 0
        self.total_lead_length_consideration = 0
        self.core_specific_weight_consideration = 0
        self.add_consideration_for_coil_height = 0
        self.e_mm = 0
        self.b_mm = 0
        self.a_mm = 0
        self.c_mm = 0
        self.d_mm = 0

    def design_calculations(self, electrical_inputs, variable_inputs, insulation_coordination):
        connection = self.db.connect()
        cur = connection.cursor()

        allowed_max_flux_density = 1.25 + (1.56 - 1.25) * min(1, int(
            electrical_inputs['short_term_peak_current'] / electrical_inputs['continuous_peak_current'] - 1))

        cur.execute(
            "select a_mm, d_mm, Ks, e_mm, f_mm, core_mass_gm, cost, c_mm, b_mm, core, core_mass_gm from cores where core=%s",
            (variable_inputs['core'],))
        result = cur.fetchmany()

        a_mm = float(result[0][0])
        b_mm = float(result[0][8])
        c_mm = float(result[0][7])
        d_mm = float(result[0][1])
        e_mm = float(result[0][3])
        f_mm = float(result[0][4])
        ks_raw = result[0][2]
        ks = float(str(ks_raw).replace('%', '')) / 100 if '%' in str(ks_raw) else float(ks_raw)
        core_mass_gm = float(result[0][5])
        cost = float(result[0][6])

        overall_core_width = a_mm * (1 if variable_inputs['core_type'] == "core type" else 2)
        core_stack = d_mm * int(variable_inputs['no_of_stacks'])
        core_area = overall_core_width * core_stack * ks * 1e-6
        core_mass = core_mass_gm * (2 if variable_inputs['core_type'] == "shell type" else 1) * int(
            variable_inputs['no_of_stacks']) * 1e-3
        core_length = e_mm
        window_width = b_mm
        window_height = c_mm

        significance = 2 if variable_inputs['core_type'] == "core type" and variable_inputs[
            'series_parallel'] == "series" else 1
        t = (electrical_inputs['inductance'] * 1e-6 * electrical_inputs['short_term_peak_current']) / (
                    allowed_max_flux_density * core_area)
        turns = math.ceil(t / significance) * significance

        minimum_gap_bw_coils = max(4 if electrical_inputs['irms'] < 50 else 6 if electrical_inputs['irms'] < 100 else 8,
                                   max(insulation_coordination['req_clearance_dist_op'],
                                       insulation_coordination['req_clearance_dist_iso']))

        cur.execute("select overall_max_width from strips where strip_wire_no = %s", (variable_inputs['cond'],))
        ans = cur.fetchone()
        strand_wise_overall_conductor_width = ans[0] if ans is not None else 0

        cur.execute("select D_mm from corner_angle where part_no = %s", (electrical_inputs['corner_angle_code'],))
        ans = cur.fetchone()
        gap_between_bobbin_coil_depth_side = ans[0] if ans is not None else 0

        first_layer_turns = round(turns / int(variable_inputs['no_of_layers']))
        second_layer_turns = first_layer_turns if (
                                                              turns - first_layer_turns) > first_layer_turns else turns - first_layer_turns
        third_layer_turns = second_layer_turns if (
                                                              turns - first_layer_turns - second_layer_turns) > second_layer_turns else turns - first_layer_turns - second_layer_turns
        fourth_layer_turns = third_layer_turns if (
                                                              turns - first_layer_turns - second_layer_turns - third_layer_turns) > third_layer_turns else turns - first_layer_turns - second_layer_turns - third_layer_turns
        fifth_layer_turns = fourth_layer_turns if (
                                                              turns - first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns) > fourth_layer_turns else turns - first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns
        sixth_layer_turns = fifth_layer_turns if (
                                                             turns - first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns - fifth_layer_turns) > fifth_layer_turns else turns - first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns - fifth_layer_turns

        bobbin_plate_thickness = max(
            (round(electrical_inputs['isolation_test_voltage']) - int(gap_between_bobbin_coil_depth_side)), 3) if \
        electrical_inputs['isolation_test_voltage'] > 2 else 2

        end_plate_thickness = round(electrical_inputs['isolation_test_voltage']) if round(
            electrical_inputs['isolation_test_voltage']) > bobbin_plate_thickness else bobbin_plate_thickness

        overall_conductor_width = (int(variable_inputs['condInParallel_w']) * strand_wise_overall_conductor_width + (
                    int(variable_inputs['condInParallel_w']) - 1) * electrical_inputs['strand_to_strand_gap'])

        turns_for_height = max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns,
                               fifth_layer_turns, sixth_layer_turns)
        window_fitment_height_side = round(
            (turns_for_height * 0.5 + 1) * overall_conductor_width + (turns_for_height * 0.5) * electrical_inputs[
                'turn_to_turn_gap'] + 2 * end_plate_thickness + 16 * electrical_inputs['end_turn_insulation_thickness'],
            2) if (variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "series") \
            else round((turns_for_height * 1) * overall_conductor_width + turns_for_height * electrical_inputs[
            'turn_to_turn_gap'] + 2 * end_plate_thickness + 16 * electrical_inputs['end_turn_insulation_thickness'], 2)

        cur.execute("select R1_mm from corner_angle where part_no=%s", (electrical_inputs['corner_angle_code'],))
        ans = cur.fetchone()
        radius = ans[0] if ans is not None else 0
        corner_add_dim_due_to_radius_f1 = radius * math.cos(
            math.pi * 0.25) + gap_between_bobbin_coil_depth_side - radius

        cur.execute("select C_mm from corner_angle where part_no=%s", (electrical_inputs['corner_angle_code'],))
        ans = cur.fetchone()
        gap_between_bobbin_coil_width_side = ans[0] if ans is not None else 0

        cur.execute("select overall_max_thickness from strips where strip_wire_no=%s", (variable_inputs['cond'],))
        ans = cur.fetchone()
        strand_wise_overall_conductor_thickness = ans[0] if ans is not None else 0

        overall_conductor_thickness = (
                    strand_wise_overall_conductor_thickness * int(variable_inputs['condInParallel_t']) + (
                        int(variable_inputs['condInParallel_t']) - 1) * electrical_inputs['strand_to_strand_gap'])
        window_fitment_width_side = round((electrical_inputs[
                                               'Gap_Between_Bobbin_Core_depth_Side'] + bobbin_plate_thickness + gap_between_bobbin_coil_width_side if overall_conductor_thickness < radius else
                                           electrical_inputs['Gap_Between_Bobbin_Core_depth_Side'] +
                                           bobbin_plate_thickness + overall_conductor_thickness + corner_add_dim_due_to_radius_f1 - overall_conductor_thickness * math.cos(
                                               math.pi * 0.25) + int(variable_inputs['no_of_layers']) *
                                           overall_conductor_thickness + (int(variable_inputs['no_of_layers']) - 1) *
                                           electrical_inputs['gap_bet_layer_to_layer']) * (
                                              2 if variable_inputs['core_type'] == "core type" else 1) + max(
            minimum_gap_bw_coils, insulation_coordination['clearance']), 2)

        core_cost_per_kg = (cost * 1000) / core_mass_gm
        total_lead_length_consideration = a_mm
        core_specific_weight_consideration = core_mass
        add_consideration_for_coil_height = f_mm

        connection.commit()
        connection.close()

        self.overall_core_width = overall_conductor_width
        self.overall_conductor_width = overall_conductor_width
        print("overall_conductor_width", overall_conductor_width)
        self.allowed_max_flux_density = allowed_max_flux_density
        print("allowed_max_flux_density", allowed_max_flux_density)
        self.core_stack = core_stack
        print("core_stack", core_stack)
        self.core_area = core_area
        print("core_area", core_area)
        self.core_mass = core_mass
        print("core_mass", core_mass)
        self.core_mass_2 = core_mass_gm
        print("core_mass_2", core_mass_gm)
        self.core_length = core_length
        print("core_length", core_length)
        self.window_width = window_width
        print("window_width", window_width)
        self.window_height = window_height
        self.window_heigth = window_height
        print("window_height", window_height)
        self.significance = significance
        print("significance", significance)
        self.bobbin_plate_thickness = bobbin_plate_thickness
        print("bobbin_plate_thickness", bobbin_plate_thickness)
        self.end_plate_thickness = end_plate_thickness
        print("end_plate_thickness", end_plate_thickness)
        self.window_fitment_height_side = window_fitment_height_side
        print("window_fitment_height_side", window_fitment_height_side)
        self.window_fitment_width_side = window_fitment_width_side
        print("window_fitment_width_side", window_fitment_width_side)
        self.core_cost_per_kg = core_cost_per_kg
        print("core_cost_per_kg", core_cost_per_kg)
        self.total_lead_length_consideration = total_lead_length_consideration
        print("total_lead_length_consideration", total_lead_length_consideration)
        self.core_specific_weight_consideration = core_specific_weight_consideration
        print("core_specific_weight_consideration", core_specific_weight_consideration)
        self.add_consideration_for_coil_height = add_consideration_for_coil_height
        print("add_consideration_for_coil_height", add_consideration_for_coil_height)
        self.e_mm = e_mm
        self.b_mm = b_mm
        self.a_mm = a_mm
        self.c_mm = c_mm
        self.d_mm = d_mm
        self.turns_for_height = turns_for_height
        self.overall_conductor_thickness = overall_conductor_thickness

    def get_variable_calculations_dict(self, electrical_inputs, variable_inputs, insulation_coordination):
        variable_calculations = amporphous_1ph_variable_calculations()
        variable_calculations.design_calculations(electrical_inputs, variable_inputs, insulation_coordination)
        variable_calculations_values = variable_calculations.__dict__
        return variable_calculations_values

if __name__ == "__main__":
    f = Inputs()
    electrical_inputs = f.electrical_inputs()
    variable_inputs = f.variable_inputs()
    insulation_values = f.insulation_values()

    f1 = amporphous_1ph_variable_calculations()
    f1.design_calculations(electrical_inputs, variable_inputs, insulation_values)
