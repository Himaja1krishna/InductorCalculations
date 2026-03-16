from database import Database


class electrical_inputs_repo:
    def __init__(self):
        self.db = Database()

    def insert_electrical_input_repo(self, user_id, project_name, data):
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()
                query = """select exists(select 1 form electrical_inputs_repository where user_id = %s and project_name = %s)"""
                params = (
                    user_id,
                    project_name
                )
                cursor.execute(query, params)
                exists = cursor.fetchone()[0]
                if exists:
                    self.insert_electrical_inputs_repo_new(data)
                else:
                    self.update_electrical_inputs_repo(user_id, project_name, data)
                connection.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Exception inserting insulation coordinations: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def insert_electrical_inputs_repo_new(self, data):
        """Insert new inductor specification"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()

                query = """INSERT INTO electrical_inputs_repository ( user_id,
                    project_name, inductance, irms, frequency, short_term_peak_current,
                    continuous_peak_current, peak_to_peak_ripple_current, max_operating_voltage,
                    insulation_type, isolation_test_voltage, termination_type, lug_type,
                    over_voltage_category, pollution_degree, material_group, corner_angle_code,
                    strand_to_strand_gap = 0.050,
                    turn_to_turn_gap = 0.050,
                    gap_bet_layer_to_layer = 0.127,
                    air_gap_location_limb = 1,
                    end_turn_insulation_thickness = 0.125,
                    Gap_Between_Bobbin_Core_width_Side = 1,
                    Gap_Between_Bobbin_Core_depth_Side =1,
                    femm_loss = 0,
                    femm_total_airgap_limb = 0
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

                cursor.execute(query, tuple(data.values()))
                connection.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Error inserting inductor spec: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def get_by_project(self, user_id, project_name):
        """Get specification by ID"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True,buffered=True)
                cursor.execute("SELECT * FROM electrical_inputs_repository WHERE user_id = %s, project_name = %s", (user_id,project_name,))
                return cursor.fetchone()
            except Exception as e:
                print(f"Error fetching spec: {e}")
                return None
            finally:
                cursor.close()
                self.db.close()

    def update_electrical_inputs_repo(self, user_id,project_name, data):
        """Update existing specification"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()

                query = """UPDATE electrical_inputs_repository SET
                    inductance = %s, irms = %s, frequency = %s,
                    short_term_peak_current = %s, continuous_peak_current = %s,
                    peak_to_peak_ripple_current = %s, max_operating_voltage = %s,
                    insulation_type = %s, isolation_test_voltage = %s,
                    termination_type = %s, log_type = %s, over_voltage_category = %s,
                    pollution_degree = %s, material_group = %s, corner_angle_code = %s
                WHERE user_id = %s and project_name = %s"""

                values = list(data.values()) + [user_id,project_name]
                cursor.execute(query, values)
                connection.commit()
                return cursor.rowcount
            except Exception as e:
                print(f"Error updating spec: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

