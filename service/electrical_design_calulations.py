import math
from database import Database
from inputs import Inputs

class electrical_design_calculations_service:

    def __init__(self):
        self.db = Database()
        self.no_of_layers = 0
        self.terminal_lug_length = 0
        self.window_utilization_factor = 0
        self.clamp_sheet_thickness = 3
        self.L_pk_Irms_per_volume = 0
        self.current_density = 0
        self.rdc_15Dc = 0
        self.coil_height = 0
        self.corner_dimension_per_side = 0
        self.flat_depth_surface_per_side = 0
        self.flat_width_surface_per_side = 0
        self.length_coil_femm = 0
        self.bobbin_plate_thickness = 0
        self.strand_wise_overall_conductor_thickness = 0
        self.strand_wise_overall_conductor_width = 0
        self.e_mm = 0
        self.b_mm = 0
        self.a_mm = 0
        self.allowed_max_flux_density = 0
        self.mass_without_clamps = 0
        self.cost_without_clamps = 0
        self.height_without_clamps = 0
        self.breadth_without_clamps = 0
        self.length_without_clamps = 0
        self.Bmax = 0
        self.total_coil_mass = 0
        self.total_coil_length = 0
        self.overall_typical_cond_area = 0
        self.overall_conductor_thickness = 0
        self.overall_conductor_width = 0
        self.d_mm = 0
        self.c_mm = 0
        self.core_area = 0
        self.core_stack = 0
        self.overall_core_width = 0
        self.core_mass_2 = 0
        self.total_mass = 0
        self.total_cost = 0
        self.total_height = 0
        self.total_breadth = 0
        self.total_length = 0
        self.wh_utilization = 0
        self.ww_utilization = 0
        self.minimum_gap_bw_coils = 0
        self.window_fitment_height_side = 0
        self.window_fitment_width_side = 0
        self.airgap_limb_location = 0
        self.turns = 0
        self.dc_coil_loss_15Dc = 0


    def design_calculations(self, electrical_inputs, variable_inputs, insulation_coordination):
        Gap_Between_Bobbin_Core_depth_Side = 1
        Gap_Between_Bobbin_Core_width_Side = 1
        end_turn_insulation_thickness = 0.125
        airgap_locations_limb = 1
        strand_to_strand_gap = 0.050
        turn_to_turn_gap = 0.050
        gap_bet_layer_to_layer = 0.13
        femm_total_airgap_limb = 0
        femm_loss = 0

        connection = self.db.connect()
        cur = connection.cursor()

        allowed_max_flux_density = 1.25 + (1.56 - 1.25) * min(1, int(electrical_inputs['short_term_peak_current'] / electrical_inputs['continuous_peak_current'] - 1)
        )

        allowed_max_flux_density = float(variable_inputs['flux_density']) if variable_inputs['flux_density'] is not None else allowed_max_flux_density

        cur.execute(
            "select a_mm, d_mm, Ks, e_mm, f_mm, core_mass_gm, cost, c_mm, b_mm, core, core_mass_gm from cores where core=%s",
            (variable_inputs['core'],)
        )
        result = cur.fetchmany()
        print("result core=", result)

        overall_core_width = result[0][0] * (1 if variable_inputs['core_type'] == "core type" else 2)

        core_stack = result[0][1] * int(variable_inputs['no_of_stacks'])
        core_area = overall_core_width * core_stack * 0.84 * 1e-6
        print("core_area", core_area)

        core_mass = result[0][5] * (2 if variable_inputs['core_type'] == "shell type" else 1)* int(variable_inputs['no_of_stacks'])*1e-3
        core_mass_2 = result[0][10]

        a_mm = result[0][0]
        b_mm = result[0][8]
        c_mm = result[0][7]
        d_mm = result[0][1]
        e_mm = result[0][3]
        f_mm = result[0][4]

        significance = 2 if variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "series" else 1

        t = (electrical_inputs['inductance'] * 1e-6 * electrical_inputs['short_term_peak_current']) / (allowed_max_flux_density * core_area)
        print("t", t)
        # turns
        turns = math.ceil(t/significance) * significance
        Bmax = round((electrical_inputs['short_term_peak_current'] * electrical_inputs['inductance'] * 1e-6) /(core_area * turns), 2)
        cur.execute("select Nom_area_mm2 from strips where strip_wire_no=%s", (variable_inputs['cond'],))
        ans = cur.fetchone()
        d_cond_area = ans[0] if ans is not None else 0
        current_density = round(
            electrical_inputs['irms'] / (d_cond_area * int(variable_inputs['condInParallel_t']) * int(variable_inputs['condInParallel_w'])), 2) if d_cond_area != 0 else 0

        first_layer_turns = round(turns / int(variable_inputs['no_of_layers']))
        second_layer_turns = first_layer_turns if (turns- first_layer_turns) > first_layer_turns else turns - first_layer_turns
        third_layer_turns = second_layer_turns if (turns- first_layer_turns - second_layer_turns) > second_layer_turns else turns - first_layer_turns - second_layer_turns
        fourth_layer_turns = third_layer_turns if (turns- first_layer_turns - second_layer_turns - third_layer_turns) > third_layer_turns else turns- first_layer_turns - second_layer_turns - third_layer_turns
        fifth_layer_turns = fourth_layer_turns if (turns- first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns) > fourth_layer_turns else turns- first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns
        sixth_layer_turns = fifth_layer_turns if (turns- first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns-fifth_layer_turns) > fifth_layer_turns else turns- first_layer_turns - second_layer_turns - third_layer_turns - fourth_layer_turns - fifth_layer_turns
        print("first_layer_turns", first_layer_turns)
        print("second_layer_turns", second_layer_turns)
        print("third_layer_turns", third_layer_turns)
        print("fourth_layer_turns", fourth_layer_turns)
        print("fifth_layer_turns", fifth_layer_turns)
        print("sixth_layer_turns", sixth_layer_turns)

        minimum_gap_bw_coils = max(
            4 if electrical_inputs['irms'] < 50 else 6 if electrical_inputs['irms'] < 100 else 8,
            max(insulation_coordination['req_clearance_dist_op'] if insulation_coordination and "req_clearance_dist_op" in insulation_coordination else 0,insulation_coordination['req_clearance_dist_iso'] if insulation_coordination and "req_clearance_dist_iso" in insulation_coordination else 0) )

        cur.execute(
            "select overall_max_width from strips where strip_wire_no = %s",
            (variable_inputs['cond'],)
        )
        ans = cur.fetchone()
        strand_wise_overall_conductor_width = ans[0] if ans is not None else 0
        print("strand_wise_overall_conductor_width",strand_wise_overall_conductor_width)

        cur.execute(
            "select D_mm from corner_angle where part_no = %s",
            (electrical_inputs['corner_angle_code'],)
        )
        ans = cur.fetchone()
        gap_between_bobbin_coil_depth_side = ans[0] if ans is not None else 0
        print("gap_between_bobbin_coil_depth_side", gap_between_bobbin_coil_depth_side)

        bobbin_plate_thickness = max((round(electrical_inputs['isolation_test_voltage']) - int(gap_between_bobbin_coil_depth_side)), 3) if electrical_inputs['isolation_test_voltage'] > 2 else 2

        end_plate_thickness = round(
            electrical_inputs['isolation_test_voltage']
        ) if round(electrical_inputs['isolation_test_voltage']) > bobbin_plate_thickness else bobbin_plate_thickness

        overall_conductor_width = (
            int(variable_inputs['condInParallel_w']) * strand_wise_overall_conductor_width + (int(variable_inputs['condInParallel_w'])-1) *strand_to_strand_gap
        )
        turns_for_height = max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns)
        print(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns)
        print("turns_for_height", turns_for_height)
        print("overall_conductor_width", overall_conductor_width)
        window_fitment_height_side = round((turns_for_height * 0.5 + 1) * overall_conductor_width + (turns_for_height * 0.5) * turn_to_turn_gap + 2 * end_plate_thickness + 16 * end_turn_insulation_thickness, 2) if (variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "series") \
                else round((turns_for_height * 1) * overall_conductor_width + turns_for_height  * turn_to_turn_gap + 2 * end_plate_thickness + 16 * end_turn_insulation_thickness, 2)

        cur.execute(
            "SELECT SUM(CASE WHEN lug_type = %s AND description = %s THEN length_mm ELSE 0 END) FROM lugs",
            (electrical_inputs['lug_type'], electrical_inputs['termination_type'])  # Just pass the tuple directly
        )
        ans = cur.fetchone()
        terminal_lug_length = ans[0] if ans is not None else 0

        cur.execute("select R1_mm from corner_angle where part_no=%s", (electrical_inputs['corner_angle_code'],))
        ans = cur.fetchone()
        radius = ans[0] if ans is not None else 0
        print("radius", radius)

        corner_add_dim_due_to_radius_f1 = radius * math.cos(
            math.pi * 0.25) + gap_between_bobbin_coil_depth_side - radius
        print("corner_add_dim_due_to_radius_f1", corner_add_dim_due_to_radius_f1)

        cur.execute("select C_mm from corner_angle where part_no=%s", (electrical_inputs['corner_angle_code'],))
        ans = cur.fetchone()
        gap_between_bobbin_coil_width_side = ans[0] if ans is not None else 0

        cur.execute("select overall_max_thickness from strips where strip_wire_no=%s",
                    (variable_inputs['cond'],))
        ans = cur.fetchone()
        strand_wise_overall_conductor_thickness = ans[0] if ans is not None else 0

        overall_conductor_thickness = (
                    strand_wise_overall_conductor_thickness * int(variable_inputs['condInParallel_t']) + (int(variable_inputs['condInParallel_t'])-1)*strand_to_strand_gap)
        window_fitment_width_side = round((Gap_Between_Bobbin_Core_depth_Side + bobbin_plate_thickness + gap_between_bobbin_coil_width_side if overall_conductor_thickness < radius else Gap_Between_Bobbin_Core_depth_Side +
             bobbin_plate_thickness + overall_conductor_thickness + corner_add_dim_due_to_radius_f1 - overall_conductor_thickness * math.cos(math.pi * 0.25) + int(variable_inputs['no_of_layers']) *
             overall_conductor_thickness + (int(variable_inputs['no_of_layers']) - 1) * gap_bet_layer_to_layer )* (2 if variable_inputs['core_type'] == "core type" else 1) + minimum_gap_bw_coils, 2)

        length_without_clamps = result[0][3] * ( 1 if variable_inputs['core_type'] == "core type" else 2)+ (insulation_coordination['clearance'] +  window_fitment_width_side if variable_inputs['core_type'] == "core type"
                                                                       else 0)
        print("length_without_clamps", length_without_clamps)

        breadth_without_clamps = core_stack + (insulation_coordination['clearance'] +window_fitment_width_side) if variable_inputs['core_type'] == "core type" else 2 * window_fitment_width_side
        print("breadth_without_clamps", breadth_without_clamps)
        flat_width_surface_per_side = round(overall_core_width + Gap_Between_Bobbin_Core_depth_Side * 2 +
            bobbin_plate_thickness *2 + corner_add_dim_due_to_radius_f1*2 -
            (overall_conductor_thickness  if overall_conductor_thickness > radius else radius) *
            2 * math.cos(math.pi * 0.25) , 2)

        corner_add_dim_due_to_radius_f2 = radius * math.cos(math.pi * 0.25) + gap_between_bobbin_coil_width_side - radius
        print("corner_add_dim_due_to_radius_f2",corner_add_dim_due_to_radius_f2)
        flat_depth_surface_per_side = round(core_stack+ Gap_Between_Bobbin_Core_width_Side*2 +bobbin_plate_thickness*2+corner_add_dim_due_to_radius_f2*2 -(
                                                overall_conductor_thickness if overall_conductor_thickness > radius else radius)*2*math.cos(math.pi * 0.25), 2)

        corner_dimension_per_side = round((math.pi / 2) * ((overall_conductor_thickness if overall_conductor_thickness > radius else radius) + overall_conductor_thickness * int(variable_inputs['no_of_layers'])+
                                                            gap_bet_layer_to_layer*(int(variable_inputs['no_of_layers'])-1)), 2)

        coil_height = round(max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns) * 0.5 *overall_conductor_width + max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns) * 0.5*
                            turn_to_turn_gap  if variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "series" else max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns)*
                             overall_conductor_width+max(first_layer_turns, second_layer_turns, third_layer_turns, fourth_layer_turns)*turn_to_turn_gap
                            , 2)
        print("coil_height",coil_height)

        coil_perimeter_layer1 = round(2 * (flat_width_surface_per_side + flat_depth_surface_per_side) + (2 * math.pi * (overall_conductor_thickness+overall_conductor_thickness * 0.5)) if overall_conductor_thickness > radius else 2 * math.pi * (radius + overall_conductor_thickness * 0.5),2)
        print(flat_depth_surface_per_side)
        print("flat_depth_surface_per_side" ,flat_width_surface_per_side)

        coil_perimeter_layer2 = round(
            coil_perimeter_layer1 + 2 * math.pi * (overall_conductor_thickness  + gap_bet_layer_to_layer), 2)
        coil_perimeter_layer3 = round(
            coil_perimeter_layer2 + 2 * math.pi * (overall_conductor_thickness  + gap_bet_layer_to_layer), 2)
        coil_perimeter_layer4 = round(
            coil_perimeter_layer3 + 2 * math.pi * (overall_conductor_thickness + gap_bet_layer_to_layer), 2)
        coil_perimeter_layer5 = round(
            coil_perimeter_layer4 + 2 * math.pi * (overall_conductor_thickness + gap_bet_layer_to_layer), 2)
        coil_perimeter_layer6 = round(
            coil_perimeter_layer5 + 2 * math.pi * (overall_conductor_thickness + gap_bet_layer_to_layer), 2)

        print("coil_perimeter_layer1",coil_perimeter_layer1)
        print("coil_perimeter_layer2", coil_perimeter_layer2)
        print("coil_perimeter_layer3", coil_perimeter_layer3)
        print("coil_perimeter_layer4", coil_perimeter_layer4)
        print("coil_perimeter_layer5", coil_perimeter_layer5)
        print("coil_perimeter_layer6", coil_perimeter_layer6)
        total_coil_length = round(
            (2 if variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "parallel" else 1) *
            (
                    coil_perimeter_layer1 * first_layer_turns +
                    (coil_perimeter_layer2 if int(variable_inputs['no_of_layers']) > 1 else 0) * second_layer_turns +
                    (coil_perimeter_layer3 if int(variable_inputs['no_of_layers']) > 2 else 0) * third_layer_turns +
                    (coil_perimeter_layer4 if int(variable_inputs['no_of_layers']) > 3 else 0) * fourth_layer_turns +
                    (coil_perimeter_layer5 if int(variable_inputs['no_of_layers']) > 4 else 0) * fifth_layer_turns +
                    (coil_perimeter_layer6 if int(variable_inputs['no_of_layers']) > 5 else 0) * sixth_layer_turns
            ),
            2
        )

        total_lead_length = round(((9 * math.pi * overall_conductor_thickness / 2) -9 * overall_conductor_thickness + 36 + result[0][0] +
                                   window_fitment_width_side + terminal_lug_length *2 if variable_inputs['core_type'] == "core type" and
                            variable_inputs['series_parallel'] == "series" else 24 -3 * overall_conductor_thickness  + (
                                               3 * math.pi * overall_conductor_thickness / 2)
                        if variable_inputs['core_type'] == "shell type" else (9 * math.pi* overall_conductor_thickness/4) -5 * overall_conductor_thickness + 18 +
                                   (window_fitment_width_side + result[0][0])/2 + terminal_lug_length if variable_inputs[
                                       'core_type'] == "core type" and
                                    variable_inputs['series_parallel'] == "parallel" else 0) , 2)

        cur.execute("select NOM_area_mm2 from strips where strip_wire_no=%s", (variable_inputs['cond'],))
        ans = cur.fetchone()
        typical_cond_area = ans[0] if ans is not None else 0

        overall_typical_cond_area = typical_cond_area * int(variable_inputs['condInParallel_w']) * int(
            variable_inputs['condInParallel_t'])

        total_coil_mass = round(((total_coil_length + total_lead_length) * overall_typical_cond_area * 1e-9) *
                                (8890 if variable_inputs['conductor_material'] == "copper" else 2703), 2)

        lead_resistance = (total_lead_length * 0.001) / (overall_typical_cond_area *
                                                         (58.5 if variable_inputs['conductor_material'] == "copper" else 35.85)) if overall_typical_cond_area !=0 else 0

        rdc_20C = (total_coil_length * 0.001) / (overall_typical_cond_area *
                                                         (58.5 if variable_inputs['conductor_material'] == "copper" else 35.85)) *(
            0.25 if variable_inputs['core_type'] == "core type" and variable_inputs['series_parallel'] == "parallel" else 1)+ lead_resistance if overall_typical_cond_area !=0 else 0


        rdc_150C = rdc_20C * (234.45 +150)/(234.45 +20) if variable_inputs['conductor_material'] == "copper" else rdc_20C *(230+150)/(230+20) 

        cur.execute("select percent_R_varaiation1 from strips where strip_wire_no=%s", (variable_inputs['cond'],))
        ans = cur.fetchone()
        percent_R_varaiation1 = ans[0] if ans is not None else 0
        min_rdc_150C = rdc_150C * (percent_R_varaiation1)

        cur.execute("select percent_R_varaiation2 from strips where strip_wire_no=%s", (variable_inputs['cond'],))
        ans = cur.fetchone()
        percent_R_varaiation2 = ans[0] if ans is not None else 0
        max_rdc_150C = rdc_150C * (percent_R_varaiation2)

        length_coil_femm = (core_stack * 2) * turns * (2 if variable_inputs['core_type'] == "core type" and
                                                        variable_inputs['series_parallel'] == "parallel" else 1)

        print("length_coil_femm", length_coil_femm)

        dc_coil_loss_150c = (electrical_inputs['irms'] ** 2) * rdc_150C

        dc_ac_coil_loss_150c = (total_coil_length * femm_loss) / length_coil_femm if femm_loss > 0 else dc_coil_loss_150c

        total_airgap = (((turns **2) *4 *math.pi * 1e-7 * core_area) / (electrical_inputs['inductance'] * 1e-6)) * 1000
        airgap_limb_location = (
            femm_total_airgap_limb if femm_total_airgap_limb > 0
            else total_airgap*0.5 )/ airgap_locations_limb

        print("airgap_limb_location:", airgap_limb_location)

        total_airgap_limb = airgap_limb_location * airgap_limb_location
        height_without_clamps = result[0][4] + airgap_limb_location
        print("height_without_clamps:", height_without_clamps)
        mass_without_clamps = core_mass + total_coil_mass

        total_length = result[0][4] * (2 if variable_inputs['core_type'] == "shell type" else 1) + (
            minimum_gap_bw_coils +
            window_fitment_width_side if variable_inputs['core_type'] == "core type" else 0)

        total_breadth = core_stack + (
            minimum_gap_bw_coils + window_fitment_width_side if variable_inputs['core_type'] == "core type"
            else 2 * window_fitment_width_side)
        total_height = result[0][5] + total_airgap_limb
        total_mass = core_mass + total_coil_mass
        core_cost_per_kg = result[0][6] * 1000 / result[0][10]

        insulation_cost = 76 if electrical_inputs['insulation_type'] == 'Enamel' else (
            85 if electrical_inputs['insulation_type'] == 'EGC' else 413)
        cond_fabrication_cost_per_kg = (533 if variable_inputs['conductor_material'] == 'copper' else 244) + insulation_cost
        total_cost = core_mass * core_cost_per_kg + total_coil_mass * cond_fabrication_cost_per_kg
        print("cost", core_mass,core_cost_per_kg,total_coil_mass,cond_fabrication_cost_per_kg)
        cost_without_clamps = core_mass * core_cost_per_kg + total_coil_mass * cond_fabrication_cost_per_kg

        total_core_loss = 0
        total_loss = dc_ac_coil_loss_150c + total_core_loss
        wh_utilization = round((window_fitment_height_side /result[0][7]) * 100, 2)
        ww_utilization = round((window_fitment_width_side / result[0][8]) * 100, 2)
        dissipation_capability_utilization =0
        req_airflow =0
        consumed_life_at_defined_conditions =0


        L_Ipk_irms_per_volume = (electrical_inputs['inductance'] * 1e-6* electrical_inputs['short_term_peak_current'] * electrical_inputs['irms'])/(length_without_clamps * breadth_without_clamps * height_without_clamps * 1e-9)

        window_utilization_factor = window_fitment_height_side * (window_fitment_width_side - insulation_coordination['clearance'] ) / (
                    result[0][7] * (result[0][8] - insulation_coordination['clearance']))
        connection.commit()
        connection.close()
        self.allowed_max_flux_density = allowed_max_flux_density
        self.no_of_layers = variable_inputs['no_of_layers']
        self.terminal_lug_length = terminal_lug_length
        self.window_utilization_factor = window_utilization_factor
        self.L_Ipk_irms_per_volume = L_Ipk_irms_per_volume
        self.current_density = current_density
        self.rdc_150C = rdc_150C
        self.coil_height = coil_height
        self.corner_dimension_per_side = corner_dimension_per_side
        self.flat_depth_surface_per_side = flat_depth_surface_per_side
        self.flat_width_surface_per_side = flat_width_surface_per_side
        self.length_coil_femm = length_coil_femm
        self.bobbin_plate_thickness = bobbin_plate_thickness
        self.strand_wise_overall_conductor_thickness = strand_wise_overall_conductor_thickness
        self.strand_wise_overall_conductor_width = strand_wise_overall_conductor_width
        self.e_mm = e_mm
        self.b_mm = b_mm
        self.a_mm = a_mm

        self.mass_without_clamps = mass_without_clamps
        self.cost_without_clamps = cost_without_clamps
        self.height_without_clamps = height_without_clamps
        self.breadth_without_clamps = breadth_without_clamps
        self.length_without_clamps = length_without_clamps
        self.Bmax = Bmax
        self.total_coil_mass = total_coil_mass
        self.total_coil_length = total_coil_length
        self.overall_typical_cond_area = overall_typical_cond_area
        self.overall_conductor_thickness = overall_conductor_thickness
        self.overall_conductor_width = overall_conductor_width
        self.d_mm = d_mm
        self.c_mm = c_mm
        self.core_area = core_area
        self.core_stack = core_stack
        self.overall_core_width = overall_core_width
        self.core_mass_2 = core_mass_2
        self.total_mass = total_mass
        self.total_cost = total_cost
        self.total_height = total_height
        self.total_breadth = total_breadth
        self.total_length = total_length
        self.wh_utilization = wh_utilization
        self.ww_utilization = ww_utilization
        self.minimum_gap_bw_coils = minimum_gap_bw_coils
        self.window_fitment_height_side = window_fitment_height_side
        self.window_fitment_width_side = window_fitment_width_side
        self.airgap_limb_location = airgap_limb_location
        self.turns = turns
        self.dc_coil_loss_150c = dc_coil_loss_150c

        values = {
            'no_of_layers': self.no_of_layers,
            'terminal_lug_length': self.terminal_lug_length,
            'window_utilization_factor': self.window_utilization_factor,
            'clamp_sheet_thickness':3,
            'L_Ipk_irms_per_volume': self.L_Ipk_irms_per_volume,
            'current_density': self.current_density,
            'rdc_150C': self.rdc_150C,
            'coil_height': self.coil_height,
            'corner_dimension_per_side': self.corner_dimension_per_side,
            'flat_depth_surface_per_side': self.flat_depth_surface_per_side,
            'flat_width_surface_per_side': self.flat_width_surface_per_side,
            'length_coil_femm': self.length_coil_femm,
            'bobbin_plate_thickness': self.bobbin_plate_thickness,
            'strand_wise_overall_conductor_thickness': self.strand_wise_overall_conductor_thickness,
            'strand_wise_overall_conductor_width': self.strand_wise_overall_conductor_width,
            'e_mm': self.e_mm,
            'b_mm': self.b_mm,
            'a_mm': self.a_mm,
            'allowed_max_flux_density': self.allowed_max_flux_density,
            'mass_without_clamps': self.mass_without_clamps,
            'cost_without_clamps': self.cost_without_clamps,
            'height_without_clamps': self.height_without_clamps,
            'breadth_without_clamps': self.breadth_without_clamps,
            'length_without_clamps': self.length_without_clamps,
            'Bmax': self.Bmax,
            'total_coil_mass': self.total_coil_mass,
            'total_coil_length': self.total_coil_length,
            'overall_typical_cond_area': self.overall_typical_cond_area,
            'overall_conductor_thickness': self.overall_conductor_thickness,
            'overall_conductor_width': self.overall_conductor_width,
            'd_mm': self.d_mm,
            'c_mm': self.c_mm,
            'core_area': self.core_area,
            'core_stack': self.core_stack,
            'overall_core_width': self.overall_core_width,
            'core_mass_2': self.core_mass_2,
            'total_mass': self.total_mass,
            'total_cost': self.total_cost,
            'total_height': self.total_height,
            'total_breadth': self.total_breadth,
            'total_length': self.total_length,
            'wh_utilization': self.wh_utilization,
            'ww_utilization': self.ww_utilization,
            'minimum_gap_bw_coils': self.minimum_gap_bw_coils,
            'window_fitment_height_side': self.window_fitment_height_side,
            'window_fitment_width_side': self.window_fitment_width_side,
            'airgap_limb_location': self.airgap_limb_location,
            'turns': self.turns,
            'dc_coil_loss_150c': self.dc_coil_loss_150c
        }
        print(values)
        return values

if __name__ == "__main__":
    f = Inputs()
    electrical_inputs = f.electrical_inputs()
    variable_inputs = f.variable_inputs()
    insulation_values = f.insulation_values()

    f1 = electrical_design_calculations_service()
    f1.design_calculations(electrical_inputs, variable_inputs, insulation_values)

