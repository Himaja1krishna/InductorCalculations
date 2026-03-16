from database import Database

class TestConditionRepo:
    def __init__(self, database=None):
        self.db = Database()

    def insert_test_condition_new(self, user_id, project_name, test_inputs):
        """Insert new row into test_condition table."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """INSERT INTO test_condition
                     (user_id, project_name, max_flux_density, window_height, window_width,
                      thermal_dissipation, aspect_ratio, thermal_design, final_condition)
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""

            values = (
                user_id,
                project_name,
                test_inputs.get("max_flux_density"),
                test_inputs.get("window_height"),
                test_inputs.get("window_width"),
                test_inputs.get("thermal_dissipation"),
                test_inputs.get("aspect_ratio"),
                test_inputs.get("thermal_design"),
                test_inputs.get("final_condition")
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Inserted successfully (test_condition).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_test_condition_update(self, user_id, project_name, test_inputs):
        """Update row in test_condition if it exists."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """UPDATE test_condition
                     SET max_flux_density = %s,
                         window_height = %s,
                         window_width = %s,
                         thermal_dissipation = %s,
                         aspect_ratio = %s,
                         thermal_design = %s,
                         final_condition = %s
                     WHERE user_id = %s AND project_name = %s"""

            values = (
                test_inputs.get("max_flux_density"),
                test_inputs.get("window_height"),
                test_inputs.get("window_width"),
                test_inputs.get("thermal_dissipation"),
                test_inputs.get("aspect_ratio"),
                test_inputs.get("thermal_design"),
                test_inputs.get("final_condition"),
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully (test_condition).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def get_test_condition_dict(self, user_id, project_name):
        """Fetch test_condition row as dictionary."""
        connection = self.db.connect()
        cursor = connection.cursor(dictionary=True)
        try:
            sql = """SELECT max_flux_density, window_height, window_width,
                            thermal_dissipation, aspect_ratio, thermal_design, final_condition
                     FROM test_condition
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

    def insert_test_condition(self, user_id, project_name, test_inputs):
        """Smart insert → update if exists, otherwise insert new."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM test_condition WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_test_condition_update(user_id, project_name, test_inputs)
            else:
                self.insert_test_condition_new(user_id, project_name, test_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()
