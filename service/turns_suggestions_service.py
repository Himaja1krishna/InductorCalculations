from tornado.http1connection import parse_int

from database import Database
from inputs import Inputs
from service.electrical_design_calulations import electrical_design_calculations_service


class turn_suggestions_service:
    def __init__(self):
        self.db = Database()
        self.sug = []
        self.Bmax_temp = []
        self.turns_temp =[]

    def get_turns_suggestions(self, electrical_inputs, variable_inputs, design_calculations):
        connection = self.db.connect()
        cursor = connection.cursor()
        turns_temp = [i if i > 0 else 1 for i in
                      range(design_calculations['turns'] - 5, design_calculations['turns'] + 6)]

        Bmax_temp = [round(design_calculations['turns'] * design_calculations['Bmax'] / i, 3)
                     for i in range(design_calculations['turns'] - 5, design_calculations['turns'] + 6)]

        sug = []

        for i in range(0, len(turns_temp)):
            if turns_temp[i] % 2 != 0:
                first_layer_turns = round(turns_temp[i] / variable_inputs['no_of_layers'])
                second_layer_turns = first_layer_turns if (turns_temp[i] - first_layer_turns) > first_layer_turns else \
                design_calculations['turns'] - first_layer_turns
                third_layer_turns = second_layer_turns if (turns_temp[
                                                               i] - first_layer_turns - second_layer_turns) > second_layer_turns else \
                design_calculations['turns'] - first_layer_turns - second_layer_turns
                fourth_layer_turns = third_layer_turns if (turns_temp[i] - first_layer_turns - second_layer_turns - third_layer_turns) > third_layer_turns else \
                design_calculations['turns'] - first_layer_turns - second_layer_turns - third_layer_turns

                cursor.execute("SELECT overall_max_width FROM strips WHERE strip_wire_no = %s",
                               (variable_inputs['cond'],))
                strand_wise_overall_conductor_width = cursor.fetchone()[0]
                print("strand_wise_overall_conductor_width", strand_wise_overall_conductor_width)

                cursor.execute("SELECT D_mm FROM corner_angle WHERE part_no = %s",
                               (electrical_inputs['corner_angle_code'],))
                gap_between_bobbin_coil_depth_side = cursor.fetchone()[0]
                print("gap_bet",gap_between_bobbin_coil_depth_side)

                bobbin_plate_thinkness = max(
                    (round(electrical_inputs['isolation_test_voltage']) - int(gap_between_bobbin_coil_depth_side)),
                    3) if electrical_inputs['isolation_test_voltage'] > 2 else 2
                print("bobbin_plate_thinkness",bobbin_plate_thinkness)
                end_plate_thinkness = round(electrical_inputs['isolation_test_voltage']) if round(
                    electrical_inputs['isolation_test_voltage']) > bobbin_plate_thinkness else bobbin_plate_thinkness
                print("end_plate_thinkness",end_plate_thinkness)

                overall_conductor_width = (variable_inputs['condInParallel_w'] * strand_wise_overall_conductor_width +
                                           (variable_inputs['condInParallel_w'] - 1) * electrical_inputs[
                                               'strand_to_strand_gap'])
                print("overall_conductor_width",overall_conductor_width)

                turns_for_height = max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns)
                print("turns_for_height",turns_for_height)

                window_fitment_height_side = round(
                    (turns_for_height * 0.5 + 1) * overall_conductor_width +
                    (turns_for_height * 0.5) * electrical_inputs['turn_to_turn_gap'] +
                    2 * end_plate_thinkness +
                    16 * electrical_inputs['end_turn_insulation_thinkness'], 2
                ) if (variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "series") else round(
                    (turns_for_height + 1) * overall_conductor_width +
                    turns_for_height * electrical_inputs['turn_to_turn_gap'] +
                    2 * end_plate_thinkness +
                    16 * electrical_inputs['end_turn_insulation_thinkness'], 2
                )
                print('window_fitment_height_side', window_fitment_height_side)

                sug.append(window_fitment_height_side)
            else:
                sug.append(sug[i - 1]) if i>1 else sug.append(0)


        # Close cursor and connection after loop
        cursor.close()
        connection.close()

        self.turns_temp = turns_temp
        self.Bmax_temp = Bmax_temp
        self.sug = sug

        print("turns_temp", turns_temp)
        print("Bmax_temp", Bmax_temp)
        print("sug", sug)

        # def calculate_and_save_turns_suggestions(self, electrical_inputs, variable_inputs, electrical_design_calculations):
            #     turns_suggestions = turn_suggestions_service()
            #     turns_suggestions.get_turns_suggestions(electrical_inputs, variable_inputs, electrical_design_calculations)
            #     turns_suggestions = turns_suggestions.__dict__
            #     turn_suggestions_repo().insert_turn_suggestions(electrical_inputs, turns_suggestions)
            #
            #
            # def get_turns_suggestions_details(self, user_id, project_name):
            #     turns_suggestions = turn_suggestions_repo().get_turns_suggestions_details(user_id, project_name)
            #     return turns_suggestions

if __name__ == "__main__":
    f = Inputs()
    electrical_inputs = f.electrical_inputs()
    thermal_inputs = f.thermal_inputs()
    variable_inputs = f.variable_inputs()
    insulation_values = f.insulation_values()

    f1 = electrical_design_calculations_service()
    design_calculations = f1.design_calculations(electrical_inputs, variable_inputs, insulation_values)

    f2 = turn_suggestions_service()
    f2.get_turns_suggestions(electrical_inputs, variable_inputs, design_calculations)

