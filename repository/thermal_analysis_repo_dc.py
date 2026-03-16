from database import Database

class WithoutAcThermalAnalysisRepo:
    def __init__(self, database=None):
        self.db = Database()

    def insert_without_ac_new(self, user_id, project_name, analysis_inputs):
        """Insert new row into without_ac_thermal_analysis."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """INSERT INTO without_ac_thermal_analysis
                     (user_id, project_name, total_heat_transfer, airflow_required, dissipation_utilization)
                     VALUES (%s, %s, %s, %s, %s)"""

            values = (
                user_id,
                project_name,
                analysis_inputs.get("total_heat_transfer_output"),
                analysis_inputs.get("airflow_required"),
                analysis_inputs.get("dissipation_utilization_output")
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Inserted successfully (without AC).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_without_ac_update(self, user_id, project_name, analysis_inputs):
        """Update row in without_ac_thermal_analysis if exists."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """UPDATE without_ac_thermal_analysis
                     SET total_heat_transfer = %s,
                         airflow_required = %s,
                         dissipation_utilization = %s
                     WHERE user_id = %s AND project_name = %s"""

            values = (
                analysis_inputs.get("total_heat_transfer_output"),
                analysis_inputs.get("airflow_required"),
                analysis_inputs.get("dissipation_utilization_output"),
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully (without AC).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def get_without_ac_dict(self, user_id, project_name):
        """Fetch analysis as dictionary for given user_id & project_name."""
        connection = self.db.connect()
        cursor = connection.cursor(dictionary=True)
        try:
            sql = """SELECT total_heat_transfer, airflow_required, dissipation_utilization
                     FROM without_ac_thermal_analysis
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

    def insert_without_ac(self, user_id, project_name, analysis_inputs):
        """Smart insert (insert new if not exists, else update)."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM without_ac_thermal_analysis WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_without_ac_update(user_id, project_name, analysis_inputs)
            else:
                self.insert_without_ac_new(user_id, project_name, analysis_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()
