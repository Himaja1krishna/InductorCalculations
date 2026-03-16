from database import Database

class Variable_inputs_repo:
    def __init__(self, database):
        self.db = Database()

    def insert_variable_inputs(self, user_id, project_name, variable_inputs):
        """
        Check if row exists → update, else insert new.
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM variable_inputs_repository WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_variable_inputs_update(user_id, project_name, variable_inputs)
            else:
                self.insert_variable_inputs_new(user_id, project_name, variable_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_variable_inputs_new(self, user_id, project_name, variable_inputs):
        """
        Insert new variable inputs into the table if the (user_id, project_name) pair does not exist.
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """INSERT INTO variable_inputs_repository
                     (user_id, project_name, core, conductor, condInParallel_t, condInParallel_w,
                      no_of_stacks, no_of_layers, flux_density, core_type, series_parallel,
                      conductor_material, split)
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

            values = (
                user_id,
                project_name,
                variable_inputs.get("core"),
                variable_inputs.get("conductor"),
                variable_inputs.get("condInParallel_t"),
                variable_inputs.get("condInParallel_w"),
                variable_inputs.get("no_of_stacks"),
                variable_inputs.get("no_of_layers"),
                variable_inputs.get("flux_density"),
                variable_inputs.get("core_type"),
                variable_inputs.get("series_parallel"),
                variable_inputs.get("conductor_material"),
                variable_inputs.get("split")
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Inserted successfully.")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            self.db.close()
            cursor.close()

    def insert_variable_inputs_update(self, user_id, project_name, variable_inputs):
        """
        Update existing variable inputs if the (user_id, project_name) already exists.
        """
        connection = self.db.connect()
        cursor = connection.cursor()

        try:
            sql = """UPDATE variable_inputs_repository
                     SET core = %s, conductor = %s, condInParallel_t = %s, condInParallel_w = %s,
                         no_of_stacks = %s, no_of_layers = %s, flux_density = %s, core_type = %s,
                         series_parallel = %s, conductor_material = %s, split = %s
                     WHERE user_id = %s AND project_name = %s"""

            values = (
                variable_inputs.get("core"),
                variable_inputs.get("conductor"),
                variable_inputs.get("condInParallel_t"),
                variable_inputs.get("condInParallel_w"),
                variable_inputs.get("no_of_stacks"),
                variable_inputs.get("no_of_layers"),
                variable_inputs.get("flux_density"),
                variable_inputs.get("core_type"),
                variable_inputs.get("series_parallel"),
                variable_inputs.get("conductor_material"),
                variable_inputs.get("split"),
                user_id,
                project_name
            )

            cursor.execute(sql, values)
            connection.commit()
            print("Updated successfully.")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            self.db.close()
            cursor.close()

    def get_variable_inputs_dict(self, user_id, project_name):
        """
        Fetch variable inputs as a dictionary for given (user_id, project_name).
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """SELECT core, conductor, condInParallel_t, condInParallel_w,
                            no_of_stacks, no_of_layers, flux_density, core_type,
                            series_parallel, conductor_material, split
                     FROM variable_inputs_repository
                     WHERE user_id = %s AND project_name = %s"""

            cursor.execute(sql, (user_id, project_name))
            rows = cursor.fetchone()
            connection.close()
            return dict(rows)

        except Exception as err:
            print(f"Error: {err}")
            return None
        finally:
            self.db.close()
            cursor.close()

