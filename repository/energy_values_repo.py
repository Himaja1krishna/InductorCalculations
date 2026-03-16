from database import Database

class EnergyValuesRepo:
    def __init__(self, database=None):
        self.db = Database()

    def insert_energy_values_new(self, user_id, project_name, energy_inputs):
        """Insert new row into energy_values table."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """INSERT INTO energy_values
                     (user_id, project_name, energy, energy_per_volume, energy_per_cost,
                      energy_per_mass, target_cell)
                     VALUES (%s, %s, %s, %s, %s, %s, %s)"""

            values = (
                user_id,
                project_name,
                energy_inputs.get("energy"),
                energy_inputs.get("energy_per_volume"),
                energy_inputs.get("energy_per_cost"),
                energy_inputs.get("energy_per_mass"),
                energy_inputs.get("target_cell"),
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Inserted successfully (energy_values).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_energy_values_update(self, user_id, project_name, energy_inputs):
        """Update energy_values row if exists."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """UPDATE energy_values
                     SET energy = %s,
                         energy_per_volume = %s,
                         energy_per_cost = %s,
                         energy_per_mass = %s,
                         target_cell = %s
                     WHERE user_id = %s AND project_name = %s"""

            values = (
                energy_inputs.get("energy"),
                energy_inputs.get("energy_per_volume"),
                energy_inputs.get("energy_per_cost"),
                energy_inputs.get("energy_per_mass"),
                energy_inputs.get("target_cell"),
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully (energy_values).")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def get_energy_values_dict(self, user_id, project_name):
        """Fetch energy_values row as dictionary."""
        connection = self.db.connect()
        cursor = connection.cursor(dictionary=True)
        try:
            sql = """SELECT energy, energy_per_volume, energy_per_cost,
                            energy_per_mass, target_cell
                     FROM energy_values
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

    def insert_energy_values(self, user_id, project_name, energy_inputs):
        """Smart insert → update if exists, otherwise insert new."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM energy_values WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_energy_values_update(user_id, project_name, energy_inputs)
            else:
                self.insert_energy_values_new(user_id, project_name, energy_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()
