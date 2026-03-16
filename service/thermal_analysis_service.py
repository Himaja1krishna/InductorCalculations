import math
from database import Database
from inputs import Inputs
from service.electrical_design_calulations import electrical_design_calculations_service

class ThermalAnalysisService:
    def __init__(self):
        self.db = Database()
        self.total_heat_transfer_C_and_R = 0
        self.dissipation_utilization_output = 0
        self.airflow_required = 0
        self.total_heat_transfer_output = 0
        self.dc_ac_coil_loss_150c = 0

    def get_thermal_analysis_(self, ac_or_dc, design_calculations, electrical_inputs, thermal_inputs, variable_inputs):
        connection = self.db.connect()
        cur = connection.cursor()
        if ac_or_dc == 1:
            spl_dc_ac_coil_loss_150c = design_calculations['dc_coil_loss_150c']
            print("spl_dc_ac_coil_loss_150c", spl_dc_ac_coil_loss_150c)
        else:
            cur.execute(
                "select femm_loss from femm_simulation_values where user_id=%s and project_name=%s",
                (electrical_inputs['user_id'], electrical_inputs['project_name'],)
            )
            ans = cur.fetchone()
            coil_loss_dc = ans[0] if ans is not None else 0
            connection.commit()

            self.dc_ac_coil_loss_150c = (design_calculations['total_coil_length'] * coil_loss_dc) / design_calculations['length_coil_femm']
            spl_dc_ac_coil_loss_150c = self.dc_ac_coil_loss_150c
            print("coil_loss_dc", coil_loss_dc)
            print("spl_dc_ac_coil_loss_150c",spl_dc_ac_coil_loss_150c)


            # Only Natural and radiation
        cur.execute(
            "update thermal_natural set NC_char_len_mm=%s, NC_char_width_mm=%s, R_char_len_mm=%s, R_char_width_mm=%s where id=1",
            (design_calculations['coil_height'],
                  (2 * design_calculations['flat_width_surface_per_side'] +2 * design_calculations['flat_depth_surface_per_side']+ 4 * design_calculations[
                      'corner_dimension_per_side']) ,design_calculations['coil_height'],
                  (2 * design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                      'flat_depth_surface_per_side'] + 4 * design_calculations[
                      'corner_dimension_per_side']),)
        )

        cur.execute(
            "update thermal_natural set NC_char_len_mm=%s, NC_char_width_mm=%s, R_char_len_mm=%s, R_char_width_mm=%s where id=2",
            (
                round((2 * design_calculations['flat_width_surface_per_side'] +2 * design_calculations['flat_depth_surface_per_side']+ 4 * design_calculations[
                      'corner_dimension_per_side'])/2,2), 2*design_calculations['coil_height'],
                round((2 * design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                    'flat_depth_surface_per_side'] + 4 * design_calculations[
                           'corner_dimension_per_side']) / 2, 2)
                ,2*design_calculations['coil_height'],)
        )

        # More updates for thermal_forced_core and thermal_forced_shell

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=1",
            (design_calculations['coil_height'],
                  design_calculations['flat_depth_surface_per_side'],design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] +design_calculations['flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']),2),
                  design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=2",
            (design_calculations['flat_depth_surface_per_side'],
                  design_calculations['coil_height'], design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),
                  round((2 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),)
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=3",
            (design_calculations['coil_height'],
                  (design_calculations['flat_depth_surface_per_side']*3/2),
                  round((2 * design_calculations['flat_width_surface_per_side'] + 0.5 * design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),
                  design_calculations['coil_height'],design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=4",
            (
                  design_calculations['flat_depth_surface_per_side'], (design_calculations['coil_height']*3/2),
                  round((2 * design_calculations['flat_width_surface_per_side'] + 0.5* design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),
                  design_calculations['coil_height'],
                  round((4 * design_calculations['flat_width_surface_per_side'] +  design_calculations[
                      'flat_depth_surface_per_side'] +
                         8 * design_calculations['corner_dimension_per_side']), 2),
            )
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=5",
            (design_calculations['coil_height'],
                  design_calculations['flat_width_surface_per_side'], round((0.5 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] +
                         2 * design_calculations['corner_dimension_per_side']), 2),
                  2* design_calculations['coil_height'],design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=6",
            (
                round((design_calculations['flat_width_surface_per_side'] * design_calculations['coil_height']) /
                       (2 * design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                           'coil_height']), 2),
                 round((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations['coil_height']),
                       2),
                 round((0.5 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                     'flat_depth_surface_per_side'] + 2 * design_calculations[
                            'corner_dimension_per_side']), 2),
                 2 * design_calculations['coil_height'],
                 round((0.5 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                     'flat_depth_surface_per_side'] + 2 * design_calculations[
                            'corner_dimension_per_side']), 2)
                 )
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=7",
            (design_calculations['coil_height'],
                  design_calculations['flat_depth_surface_per_side'], design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),
                  design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_core set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=8",
            (
                  design_calculations['flat_depth_surface_per_side'],design_calculations['coil_height'], design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),
                  round((2 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] +
                         4 * design_calculations['corner_dimension_per_side']), 2),)
        )


        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=1",
            (design_calculations['coil_height'],
                  2 * design_calculations['flat_depth_surface_per_side'] , design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + 4 * design_calculations[
                      'corner_dimension_per_side']), 2),
                  design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=2",
            (design_calculations['flat_depth_surface_per_side'], 2*design_calculations['coil_height'],design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + 4 * design_calculations[
                      'corner_dimension_per_side']), 2),
                  round(((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                      'corner_dimension_per_side']) * design_calculations['coil_height']) /
                        ((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                            'corner_dimension_per_side'] + design_calculations['coil_height']) * 2), 2))
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=3",
            (design_calculations['coil_height'],
                  2 * design_calculations['flat_depth_surface_per_side'],
                  round(( design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                      'corner_dimension_per_side']), 2), 2*design_calculations['coil_height'],
                  design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=4",
            (design_calculations['flat_depth_surface_per_side'], 2*design_calculations['coil_height'],
                  round(( design_calculations['flat_width_surface_per_side'] + 2 * design_calculations['corner_dimension_per_side']), 2),
                  2*design_calculations['coil_height'],
                  round(((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                      'corner_dimension_per_side']) * design_calculations['coil_height']) /
                        ((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                            'corner_dimension_per_side'] + design_calculations['coil_height']) * 2), 2))
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=5",
            (design_calculations['coil_height'],
                  design_calculations['flat_depth_surface_per_side'],
                  round((0.5 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] + 2 * design_calculations[
                             'corner_dimension_per_side']), 2)
                      ,
                  2*design_calculations['coil_height'], design_calculations['coil_height']),
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=6",
            (round((design_calculations['flat_width_surface_per_side'] * design_calculations['coil_height'])/
                        (2* design_calculations['flat_width_surface_per_side']+2*design_calculations['coil_height']), 2),
                  round((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations['coil_height']), 2),
                  round((0.5 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] + 2 * design_calculations[
                             'corner_dimension_per_side']), 2),
                  2*design_calculations['coil_height'],
                  round((0.5 * design_calculations['flat_width_surface_per_side'] + design_calculations[
                      'flat_depth_surface_per_side'] + 2 * design_calculations[
                             'corner_dimension_per_side']), 2)
                  )
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=7",
            (design_calculations['coil_height'],
                  2 * design_calculations['flat_depth_surface_per_side'], design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + 4 * design_calculations[
                      'corner_dimension_per_side']), 2),
                  design_calculations['coil_height'])
        )

        cur.execute(
            "update thermal_forced_shell set NC_char_len_mm=%s, NC_char_width_mm=%s, FC_char_len_mm=%s, FC_char_width_mm=%s, char_len_NC_mm=%s where id=8",
            (design_calculations['flat_depth_surface_per_side'], 2*design_calculations['coil_height'],design_calculations['coil_height'],
                  round((2 * design_calculations['flat_width_surface_per_side'] + 4 * design_calculations[
                      'corner_dimension_per_side']), 2),
                  round(((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                      'corner_dimension_per_side']) * design_calculations['coil_height']) /
                        ((design_calculations['flat_width_surface_per_side'] + 2 * design_calculations[
                            'corner_dimension_per_side'] + design_calculations['coil_height']) * 2), 2))
        )

        cur.execute("select NC_char_len_mm from thermal_natural where id =1")
        NC_char_len_mm1 = cur.fetchone()[0]
        cur.execute("select NC_char_len_mm from thermal_natural where id =2")
        NC_char_len_mm2 = cur.fetchone()[0]
        cur.execute("select NC_char_width_mm from thermal_natural where id =1")
        NC_char_width_mm1 = cur.fetchone()[0]
        cur.execute("select NC_char_width_mm from thermal_natural where id =2")
        NC_char_width_mm2 = cur.fetchone()[0]

        natural_convec_mounting_arrang = thermal_inputs['cooling_method'] + ' - ' + thermal_inputs['mounting_arrangement']
        char_len_NC = NC_char_len_mm1 if natural_convec_mounting_arrang == "Natural Convection - Vertical" else NC_char_len_mm2
        char_width_NC = NC_char_width_mm1 if natural_convec_mounting_arrang == "Natural Convection - Vertical" else NC_char_width_mm2

        forced_convec_mounting = thermal_inputs['air_flow_direction'] + '-' + thermal_inputs['mounting_arrangement']
        cur.execute("select FC_char_len_mm from thermal_forced_core where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        FC_char_len_mm_core = ans[0] if ans is not None else 0
        cur.execute("select FC_char_len_mm from thermal_forced_shell where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        FC_char_len_mm_shell = ans[0] if ans is not None else 0
        cur.execute("select FC_char_width_mm from thermal_forced_core where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        FC_char_width_mm_core = ans[0] if ans is not None else 0
        cur.execute("select FC_char_width_mm from thermal_forced_shell where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        FC_char_width_mm_shell = ans[0] if ans is not None else 0

        char_len_FC = FC_char_len_mm_core if variable_inputs['core_type'] == "core type" else FC_char_len_mm_shell
        char_width_FC = FC_char_width_mm_core if variable_inputs['core_type'] == "core type" else FC_char_width_mm_shell

        # Thermal Calculations
        surface_area_consideration = natural_convec_mounting_arrang if thermal_inputs[
                                                                           'cooling_method'] == "Natural Convection" else forced_convec_mounting

        # Natural or free air convection per coil
        cur.execute("select NC_char_len_mm from thermal_forced_core where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        NC_char_len_mm_core = ans[0] if ans is not None else 0
        cur.execute("select NC_char_len_mm from thermal_forced_shell where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        NC_char_len_mm_shell = ans[0] if ans is not None else 0
        cur.execute("select NC_char_width_mm from thermal_forced_core where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        NC_char_width_mm_core = ans[0] if ans is not None else 0
        cur.execute("select NC_char_width_mm from thermal_forced_shell where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        NC_char_width_mm_shell = ans[0] if ans is not None else 0

        length_L = round(((NC_char_len_mm_core if variable_inputs['core_type'] == "core type" else NC_char_len_mm_shell) if surface_area_consideration == forced_convec_mounting else char_len_NC) / 1000, 3)
        width_W = round(((NC_char_width_mm_core if variable_inputs['core_type'] == "core type" else NC_char_width_mm_shell) if surface_area_consideration == forced_convec_mounting else char_width_NC) / 1000, 3)

        exposed_surface_area = length_L * width_W
        max_inlet_temp_T = 55
        max_allowed_surface_temp_Ts = thermal_inputs['max_allow_surface_temp']
        temp_rise_deltaT = max_allowed_surface_temp_Ts - max_inlet_temp_T
        film_temp_Tf_C = (max_inlet_temp_T + max_allowed_surface_temp_Ts) / 2
        film_temp_Tf_K = 273.15 + film_temp_Tf_C

        ##Altitude correction factors for air properties
        altitude = 0
        ref_temp_op_con_avg_film_temp_C = film_temp_Tf_C
        ref_temp_op_con_avg_film_temp_K = film_temp_Tf_K
        ref_temp_at_alti_less_than_trop_range = 15 - 0.0065 * altitude   # troposphere upto 11000m height
        abs_pressure = math.pow((1 - 2.25577 * altitude *1e-5), 5.25588) * 101325
        acc_due_to_gravity = round(math.pow((6400000 / (6400000 + altitude)), 2) * 9.80665, 3)
        dynamic_viscosity = (((1.47 * 1e-6 * math.pow(ref_temp_op_con_avg_film_temp_K, 1.5)) /
                              (ref_temp_op_con_avg_film_temp_K + 113)) * (1 + 1.53 * 1e-4 * math.pow((ref_temp_op_con_avg_film_temp_K / 113) - 1,  2)))
        density = round(((273.15 + 15) / ref_temp_op_con_avg_film_temp_K) * (abs_pressure / 101325) * 1.225, 3)
        kinematic_viscosity_v_alt = dynamic_viscosity / density
        specific_heat_capacity_Cp_alt = round((28.11 + 0.1967 * 1e-2 * ref_temp_op_con_avg_film_temp_K + 0.4802 * 1e-5 * math.pow(ref_temp_op_con_avg_film_temp_K, 2) - 1.966 * 1e-9 * math.pow(ref_temp_op_con_avg_film_temp_K, 3)) / 28.95, 3)
        thermal_conductivity_k_alt = round(1.5207 * 1e-11 * math.pow(ref_temp_op_con_avg_film_temp_K, 3) - 4.8574 * 1e-8 * math.pow(ref_temp_op_con_avg_film_temp_K, 2) + 1.0184 * 1e-4 * ref_temp_op_con_avg_film_temp_K - 3.933 * 1e-4, 6)
        prandtl_number_Pr_alt = round(specific_heat_capacity_Cp_alt * 1000 * dynamic_viscosity / thermal_conductivity_k_alt, 6)

        kinematic_viscosity_v = kinematic_viscosity_v_alt
        prandtl_number_Pr = round(prandtl_number_Pr_alt, 3)
        thermal_conductivity_k = thermal_conductivity_k_alt
        coeff_volumetric_expansion = round(1 / film_temp_Tf_K, 6)
        gravitational_force = round(acc_due_to_gravity, 2)

        grashof_number_Grn = round((gravitational_force * coeff_volumetric_expansion * temp_rise_deltaT * math.pow(length_L, 3)) / math.pow(kinematic_viscosity_v, 2), 3)
        rayleigh_number_Ra = grashof_number_Grn * prandtl_number_Pr
        nusselt_number_Nu_NC = round((math.pow(0.825 + ((0.387 * math.pow(rayleigh_number_Ra, 1 / 6)) / (math.pow(1 + math.pow(0.492 / prandtl_number_Pr, 9 / 16), 8/27))), 2)), 2)
        heat_transfer_coefficient_h_NC = round(0 if thermal_conductivity_k == 0 else (nusselt_number_Nu_NC * thermal_conductivity_k / length_L if length_L!=0 else 1), 2)
        heat_transfer_q_NC = round(exposed_surface_area * temp_rise_deltaT * heat_transfer_coefficient_h_NC, 2)

        # Radiation per coil
        cur.execute("select R_char_len_mm from thermal_natural where id=1")
        R_char_len_mm1 = cur.fetchone()[0]
        cur.execute("select R_char_len_mm from thermal_natural where id=2")
        R_char_len_mm2 = cur.fetchone()[0]
        cur.execute("select R_char_width_mm from thermal_natural where id=1")
        R_char_width_mm1 = cur.fetchone()[0]
        cur.execute("select R_char_width_mm from thermal_natural where id=2")
        R_char_width_mm2 = cur.fetchone()[0]
        length_R = (R_char_len_mm1 if natural_convec_mounting_arrang == 'Natural Convection - Vertical' else R_char_len_mm2) / 1000
        width_R = (R_char_width_mm1 if natural_convec_mounting_arrang == 'Natural Convection - Vertical' else R_char_width_mm2) / 1000

        exposed_surface_area_rad = length_R * width_R
        ambient_temp_C = max_inlet_temp_T
        ambient_temp_K = 273.15 + ambient_temp_C
        surface_temp_C = max_allowed_surface_temp_Ts
        surface_temp_K = 273.15 + surface_temp_C
        emissivity = 0.8
        stefan_boltzmann_constant = 0.0000000567
        heat_transfer_coefficient_h_RAD = round(
            emissivity * stefan_boltzmann_constant * (math.pow(surface_temp_K, 4) - math.pow(ambient_temp_K, 4)) / (
                        surface_temp_K - ambient_temp_K), 2)
        heat_transfer_q_RAD = round(
            heat_transfer_coefficient_h_RAD * exposed_surface_area_rad * (surface_temp_K - ambient_temp_K), 3)

        # combined forced convection per coil
        char_len = char_len_FC / 1000
        char_width = char_width_FC / 1000
        exposed_surface_area_comb = char_len * char_width
        velocity = 0 if char_len == 0 else thermal_inputs['air_flow']
        reynolds_num_Re_for_forced_convec_len = round(velocity * char_len / kinematic_viscosity_v, 2)
        nusselt_number_Nu_FC = 0
        if prandtl_number_Pr > 0.6 and reynolds_num_Re_for_forced_convec_len < 5 * 1e5:
            nusselt_number_Nu_FC = (
                        0.664 * math.pow(reynolds_num_Re_for_forced_convec_len, 0.5) * math.pow(prandtl_number_Pr,
                                                                                                1 / 3))
        else:
            if prandtl_number_Pr_alt >= 0.6 and prandtl_number_Pr <= 60 and 5 * 1e5 <= reynolds_num_Re_for_forced_convec_len <= 1e7:
                nusselt_number_Nu_FC = (
                            0.037 * math.pow(reynolds_num_Re_for_forced_convec_len, 0.8) * math.pow(prandtl_number_Pr,
                                                                                                    1 / 3))

        heat_transfer_coefficient_h_CF_for_forced_convec_len = 0 if velocity == 0 or char_len == 0 else thermal_conductivity_k * nusselt_number_Nu_FC / char_len
        cur.execute("select char_len_NC_mm from thermal_forced_core where mounting_direction=%s",
                    (forced_convec_mounting,))
        ans = cur.fetchone()
        char_len_NC_mm = ans[0] if ans is not None else 0

        length_for_NC_in_forced = (char_len_NC_mm if variable_inputs[
                                                         'core_type'] == 'core type' else char_len_NC_mm) / 1000
        width_for_NC_in_forced = exposed_surface_area_comb / length_for_NC_in_forced if length_for_NC_in_forced > 0 else 0

        grashof_number_Gr_for_forced = (gravitational_force * coeff_volumetric_expansion * temp_rise_deltaT * math.pow(char_len, 3)) / (math.pow(kinematic_viscosity_v, 2))
        rayleigh_number_Ra_for_NC_based_on_len = grashof_number_Gr_for_forced * prandtl_number_Pr


        flow_type_based_on_reynolds_num = "Laminar" if reynolds_num_Re_for_forced_convec_len <5 * 1e5 else (
            "Turbulent" if reynolds_num_Re_for_forced_convec_len else "Critical")
        boundary_layer_thickness_for_FC = 0 if velocity == 0 else (
                    4.91 * char_len / (math.pow(reynolds_num_Re_for_forced_convec_len, 1 / 2)) if reynolds_num_Re_for_forced_convec_len <1e7 else 'Critical')

        Gr_by_sq_Re = 1e10 if reynolds_num_Re_for_forced_convec_len == 0 else grashof_number_Gr_for_forced / (
            math.pow(reynolds_num_Re_for_forced_convec_len, 2))
        convection_flow = "Forced Convection" if Gr_by_sq_Re < 0.1 else (
            "Natural Convection" if Gr_by_sq_Re > 10 else "Combined convection")

        grashof_number_Gr_for_NC_alone = (gravitational_force * coeff_volumetric_expansion * temp_rise_deltaT * math.pow(length_for_NC_in_forced, 3)) / (math.pow(kinematic_viscosity_v, 2))
        rayleigh_number_Ra_for_NC_alone = grashof_number_Gr_for_NC_alone * prandtl_number_Pr
        nusselt_number_Nu_NC_comb = math.pow((0.825 + (0.387 * math.pow(rayleigh_number_Ra_for_NC_alone, 1 / 6)) /
            math.pow(1 + math.pow(0.492 / prandtl_number_Pr, 9 / 16), 8 / 27)), 2)

        heat_transfer_coefficient_h_NC_comb = 0 if thermal_conductivity_k == 0 else nusselt_number_Nu_NC_comb * thermal_conductivity_k / length_for_NC_in_forced if length_for_NC_in_forced > 0 else 0
        corrected_nusselt_number_NC_comb = nusselt_number_Nu_NC_comb * char_len/length_for_NC_in_forced\
            if convection_flow == thermal_inputs['cooling_method'] and heat_transfer_coefficient_h_CF_for_forced_convec_len > heat_transfer_coefficient_h_NC_comb else nusselt_number_Nu_NC_comb

        finalized_len_for_comb_convection = length_for_NC_in_forced if(convection_flow == 'Natural Convection' or heat_transfer_coefficient_h_NC_comb > heat_transfer_coefficient_h_CF_for_forced_convec_len) else char_len
        corrected_nusselt_number_Nu_FC = nusselt_number_Nu_FC * char_len / length_for_NC_in_forced if convection_flow == "Combined Convection" and heat_transfer_coefficient_h_CF_for_forced_convec_len < heat_transfer_coefficient_h_NC_comb else nusselt_number_Nu_FC

        exponent_factor_comb_nusselt_number = 3 if thermal_inputs['mounting_arrangement'] == "Vertical" else 4  # need to change
        combined_nusselt_number = 0 if thermal_inputs['cooling_method'] == "Natural Convection" else (math.pow(abs(math.pow(corrected_nusselt_number_NC_comb, exponent_factor_comb_nusselt_number) -
                                        math.pow(corrected_nusselt_number_Nu_FC, exponent_factor_comb_nusselt_number)), 1 / exponent_factor_comb_nusselt_number)
                                        if forced_convec_mounting == "D1-Vertical" or forced_convec_mounting == "D2-Vertical" else
                                       math.pow(abs(math.pow(corrected_nusselt_number_NC_comb, exponent_factor_comb_nusselt_number) +
                                        math.pow(corrected_nusselt_number_Nu_FC, exponent_factor_comb_nusselt_number)), 1 / exponent_factor_comb_nusselt_number))
        combined_heat_transfer_coeff = combined_nusselt_number * thermal_conductivity_k / finalized_len_for_comb_convection if finalized_len_for_comb_convection >0 else 0

        power_loss_capability_NC_alone = heat_transfer_coefficient_h_NC_comb * exposed_surface_area_comb * temp_rise_deltaT
        power_loss_capability_FC_alone = heat_transfer_coefficient_h_CF_for_forced_convec_len * exposed_surface_area_comb * temp_rise_deltaT
        power_loss_capability_comb_convec = combined_heat_transfer_coeff * exposed_surface_area_comb * temp_rise_deltaT

        overall_heat_transfer_coeff = (heat_transfer_coefficient_h_NC * exposed_surface_area_comb + heat_transfer_coefficient_h_RAD * exposed_surface_area_rad+ combined_heat_transfer_coeff*exposed_surface_area_comb) / exposed_surface_area_rad
        total_heat_transfer_C_and_R = (power_loss_capability_comb_convec + heat_transfer_q_RAD + heat_transfer_q_NC) * ( 2 if variable_inputs['core_type'] == "core type" else 1)

        ratio_of_heat_dissipation_to_heat_loss = total_heat_transfer_C_and_R *100/ 139.866
        power_to_be_dissipated_through_comb_FC = 0  if (spl_dc_ac_coil_loss_150c / (2 if variable_inputs['core_type'] == "core type" else 1)) - \
        (heat_transfer_q_NC + heat_transfer_q_RAD) < 0 else (spl_dc_ac_coil_loss_150c / (2 if variable_inputs['core_type'] == "core type" else 1)) -\
        (heat_transfer_q_NC + heat_transfer_q_RAD)

        x =(exposed_surface_area_comb * temp_rise_deltaT)

        req_comb_HC_per_coil_for_FC = power_to_be_dissipated_through_comb_FC /x if x>0 else 0
        req_comb_nusselt_number = req_comb_HC_per_coil_for_FC * char_len / thermal_conductivity_k
        req_nusselt_number_FC = 0 if req_comb_nusselt_number == 0 else (math.pow(abs(math.pow(req_comb_nusselt_number, exponent_factor_comb_nusselt_number) + math.pow(corrected_nusselt_number_NC_comb, exponent_factor_comb_nusselt_number)), 1 / exponent_factor_comb_nusselt_number) if forced_convec_mounting == "D1-Vertical" or forced_convec_mounting == "D3-Horizontal" else math.pow(abs(math.pow(req_comb_nusselt_number, exponent_factor_comb_nusselt_number) + math.pow(corrected_nusselt_number_NC_comb, exponent_factor_comb_nusselt_number)), 1 / exponent_factor_comb_nusselt_number))

        req_heat_transfer_coeff_FC = req_nusselt_number_FC * thermal_conductivity_k / char_len if char_len > 0 else 0
        req_reynolds_number_Re = 0 if req_heat_transfer_coeff_FC <= 0 else (math.pow(req_nusselt_number_FC/0.664/math.pow(prandtl_number_Pr, 1/3), 1/0.5) if math.pow(req_nusselt_number_FC/0.664/math.pow(prandtl_number_Pr, 1/3), 1/0.5) < 5*1e5 else
                                                                            math.pow(req_nusselt_number_FC / 0.037 / math.pow(prandtl_number_Pr, 1 / 3), 1 / 0.8))
        req_velocity_for_total_power_loss_per_coil = round(req_reynolds_number_Re * kinematic_viscosity_v / char_len if char_len > 0 else 0 , 2)

        total_heat_transfer_output = round(total_heat_transfer_C_and_R, 2)

        airflow_required = req_velocity_for_total_power_loss_per_coil

        dissipation_utilization = (spl_dc_ac_coil_loss_150c * 100) / total_heat_transfer_C_and_R

        dissipation_utilization_output = round(dissipation_utilization, 2)

        connection.commit()
        connection.close()

        self.total_heat_transfer_output = total_heat_transfer_output
        self.airflow_required = airflow_required
        self.dissipation_utilization_output = dissipation_utilization_output
        self.total_heat_transfer_C_and_R = total_heat_transfer_C_and_R
        print("total_heat_transfer_output 43.622",total_heat_transfer_output)
        print("airflow_required 0",airflow_required)
        print("dissipation_utilization_output 89.3",dissipation_utilization_output)
        print("total_heat_transfer_C_and_R 43.622",total_heat_transfer_C_and_R)

        # def calculate_and_save_thermal_analysis_dc(self, ac_or_dc, design_calculations, electrical_inputs, thermal_inputs, variable_inputs):
        #     without_ac_thermal_output = ThermalAnalysisService()
        #     without_ac_thermal_output.get_thermal_analysis_(1, design_calculations,electrical_inputs, thermal_inputs, variable_inputs)
        #     without_ac_thermal_output = without_ac_thermal_output.__dict__
        #     without_ac_thermal_output_repo =thermal_analysis_repo()
        #     without_ac_thermal_output_repo.insert_thermal_analysis_repo(electrical_inputs, without_ac_thermal_output)
        #
        # def save_thermal_analysis_ac(self, user_id, project_name, electrical_inputs, thermal_inputs):
        #     variable_inputs = variable_input_repo().get_variable_inputs(user_id, project_name)
        #     design_calculations = electrical_design_calculations_repo().get_design_calculations(user_id, project_name)
        #
        #     with_ac_thermal_output = ThermalAnalysisService()
        #     with_ac_thermal_output.get_thermal_analysis_(0, design_calculations, electrical_inputs, thermal_inputs, variable_inputs)
        #     without_ac_thermal_output = with_ac_thermal_output.__dict__
        #
        #     with_ac_thermal_output_repo = thermal_analysis_repo_ac()
        #     with_ac_thermal_output_repo.insert_thermal_analysis_ac_repo(electrical_inputs, with_ac_thermal_output)

if __name__ == "__main__":
    f = Inputs()
    electrical_inputs = f.electrical_inputs()
    thermal_inputs = f.thermal_inputs()
    variable_inputs = f.variable_inputs()
    insulation_values = f.insulation_values()

    f1 = electrical_design_calculations_service()
    design_calculations = f1.design_calculations(electrical_inputs, variable_inputs, insulation_values)

    f2 = ThermalAnalysisService()
    f2.get_thermal_analysis_(0, design_calculations, electrical_inputs, thermal_inputs, variable_inputs)







