from database import Database

class Thermal_inputs_repo:
    def __init__(self, database):
        self.db = Database()

    def insert_thermal_inputs(self, user_id, project_name, thermal_inputs):
        """
        Check if row exists → update, else insert new.
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM thermal_inputs_repository WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_thermal_inputs_update(user_id, project_name, thermal_inputs)
            else:
                self.insert_thermal_inputs_new(user_id, project_name, thermal_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_thermal_inputs_new(self, user_id, project_name, thermal_inputs):
        """
        Insert new thermal inputs into the table if the (user_id, project_name) pair does not exist.
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """INSERT INTO thermal_inputs_repository
                     (user_id, project_name, air_flow, max_allow_surface_temp,
                      cooling_method, mounting_arrangement, air_flow_direction)
                     VALUES (%s, %s, %s, %s, %s, %s, %s)"""

            values = (
                user_id,
                project_name,
                thermal_inputs.get("air_flow"),
                thermal_inputs.get("max_allow_surface_temp"),
                thermal_inputs.get("cooling_method"),
                thermal_inputs.get("mounting_arrangement"),
                thermal_inputs.get("air_flow_direction")
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Inserted successfully.")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_thermal_inputs_update(self, user_id, project_name, thermal_inputs):
        """
        Update existing thermal inputs if the (user_id, project_name) already exists.
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """UPDATE thermal_inputs_repository
                     SET air_flow = %s, max_allow_surface_temp = %s,
                         cooling_method = %s, mounting_arrangement = %s,
                         air_flow_direction = %s
                     WHERE user_id = %s AND project_name = %s"""

            values = (
                thermal_inputs.get("air_flow"),
                thermal_inputs.get("max_allow_surface_temp"),
                thermal_inputs.get("cooling_method"),
                thermal_inputs.get("mounting_arrangement"),
                thermal_inputs.get("air_flow_direction"),
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully.")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def get_thermal_inputs_dict(self, user_id, project_name):
        """
        Fetch thermal inputs as a dictionary for given (user_id, project_name).
        """
        connection = self.db.connect()
        cursor = connection.cursor(dictionary=True)  # fetch rows as dict
        try:
            sql = """SELECT air_flow, max_allow_surface_temp, cooling_method,
                            mounting_arrangement, air_flow_direction
                     FROM thermal_inputs_repository
                     WHERE user_id = %s AND project_name = %s"""

            cursor.execute(sql, (user_id, project_name))
            row = cursor.fetchone()
            return row if row else None
        except Exception as err:
            print(f"Error: {err}")
            return None
        finally:
            cursor.close()
            self.db.close()


