class Inputs:
    def electrical_inputs(self):
        electrical_inputs = {
            "user_id": 1,
            "project_name": "project1",
            "inductance": 750.0,
            "irms": 56.28,
            "frequency": 2000.0,
            "short_term_peak_current": 61.6,
            "continuous_peak_current": 61.6,
            "peak_to_peak_ripple_current": 20.0,
            "max_operating_voltage": 750,
            "insulation_type": "Enamel",
            "isolation_test_voltage": 3.4,
            "termination_type": "Straight Busbar",
            "lug_type": "CCT16-8",
            "over_voltage_category": "OV2",
            "pollution_degree":"PD3A",
            "material_group": "MG3A",
            "corner_angle_code": 'C-ANG-0-0',
         
        }
        return electrical_inputs

    def variable_inputs(self, phase=None, core=None):
        """Return variable input defaults appropriate for the given phase/core combo.

        If phase/core are not provided, returns the legacy 1ph-crgo defaults.
        """
        base = {
            "core": "UMCCC-400",
            "cond": "STRIP : 3.15 x 0.90",
            "condInParallel_t": 6,
            "condInParallel_w": 1,
            "flux_density": 1,
            "conductor_material": "copper",
            "split": 1,
        }

        is_kool = core and core.lower().startswith("kool")
        is_3ph = phase and "3" in phase

        if is_kool:
            base["blocks_in_width"] = 1
            base["blocks_in_depth"] = 1
            base["blocks_in_length"] = 1
            base["blocks_in_height"] = 1

        if not (is_3ph and is_kool):
            base["no_of_stacks"] = 1

        base["no_of_layers"] = 1

        if not is_3ph:
            base["core_type"] = "core type"
            base["series_parallel"] = "series"

        return base


    def insulation_values(self):
        """Stub defaults -- real values come from insulation_coordination_service at runtime."""
        return {
            "creepage": 0,
            "clearance": 0,
            "req_clearance_dist_op": 0,
            "req_clearance_dist_iso": 0,
        }

    def thermal_inputs(self):
        thermal_inputs = {
            "user_id": 1,
            "project_name": "project1",
            "air_flow": 0,
            "max_allow_surface_temp": 145,
            "cooling_method": "Natural Convection" ,
            "mounting_arrangement": "Vertical" ,
            "air_flow_direction":"D2"
        }
        return thermal_inputs

