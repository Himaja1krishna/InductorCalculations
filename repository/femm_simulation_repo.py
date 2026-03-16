from database import Database

class FemmSimulationValuesRepo:
    def __init__(self, database=None):
        self.db = Database()

    def insert_femm_values_new(self, user_id, project_name, femm_inputs):
        """Insert new FEMM simulation values row."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """INSERT INTO femm_simulation_values
                     (user_id, project_name, inductance, adjusted_airgap, femm_loss, total_coil_losses)
                     VALUES (%s, %s, %s, %s, %s, %s)"""

            values = (
                user_id,
                project_name,
                femm_inputs.get("inductance"),
                femm_inputs.get("adjusted_airgap"),
                femm_inputs.get("femm_loss"),
                femm_inputs.get("total_coil_losses")
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Inserted successfully (femm_simulation_values).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_femm_values_update(self, user_id, project_name, femm_inputs):
        """Update FEMM simulation values row if exists."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """UPDATE femm_simulation_values
                     SET inductance = %s,
                         adjusted_airgap = %s,
                         femm_loss = %s,
                         total_coil_losses = %s
                     WHERE user_id = %s AND project_name = %s"""

            values = (
                femm_inputs.get("inductance"),
                femm_inputs.get("adjusted_airgap"),
                femm_inputs.get("femm_loss"),
                femm_inputs.get("total_coil_losses"),
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully (femm_simulation_values).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def get_femm_values_dict(self, user_id, project_name):
        """Fetch FEMM simulation values as dictionary."""
        connection = self.db.connect()
        cursor = connection.cursor(dictionary=True)
        try:
            sql = """SELECT inductance, adjusted_airgap, femm_loss, total_coil_losses
                     FROM femm_simulation_values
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

    def insert_femm_values(self, user_id, project_name, femm_inputs):
        """Smart insert → update if exists, otherwise insert new."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM femm_simulation_values WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_femm_values_update(user_id, project_name, femm_inputs)
            else:
                self.insert_femm_values_new(user_id, project_name, femm_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()


    def insert_coil_losses(self, user_id, project_name, total_femm_loss, total_coil_loss):
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM femm_simulation_values WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_coil_loss_updated(user_id, project_name, total_femm_loss,total_coil_loss)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_coil_loss_updated(self, user_id, project_name, total_femm_loss, total_coil_loss):
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """UPDATE femm_simulation_values
                             SET femm_loss = %s,
                                 total_coil_losses = %s
                             WHERE user_id = %s AND project_name = %s"""

            values = (
                total_femm_loss,
                total_coil_loss,
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully (femm_simulation_values).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def get_coil_losses(self, user_id, project_name):
        connection = self.db.connect()
        cursor = connection.cursor(dictionary=True)
        try:
            sql = """SELECT total_coil_losses
                             FROM femm_simulation_values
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



if __name__ == "__main__":
    repo = FemmSimulationValuesRepo()
    print(repo.get_femm_values_dict(1, "project1"))