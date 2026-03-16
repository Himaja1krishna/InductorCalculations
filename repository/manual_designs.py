from database import Database


class ManualDesignsRepository:
    def __init__(self):
        self.db = Database()

    def insert_manual_design(self, project_name, manual_design):
        """Insert a new manual design record"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()

                query = """INSERT INTO manual_designs (
                       project_name, core, conductor, condInParallel_t,
                       condInParallel_w, no_of_stacks, no_of_layers,
                       flux_density, core_type, series_parallel,
                       conductor_material, split
                   ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

                cursor.execute(query, (
                    project_name,
                    manual_design['core'],
                    manual_design['conductor'],
                    manual_design['condInParallel_t'],
                    manual_design['condInParallel_w'],
                    manual_design['no_of_stacks'],
                    manual_design['no_of_layers'],
                    manual_design['flux_density'],
                    manual_design['core_type'],
                    manual_design['series_parallel'],
                    manual_design['conductor_material'],
                    manual_design['split']
                ))

                connection.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Exception inserting manual design: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def update_manual_design(self, project_name, manual_design):
        """Update an existing manual design record"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()

                query = """UPDATE manual_designs SET
                       core = %s,
                       conductor = %s,
                       condInParallel_t = %s,
                       condInParallel_w = %s,
                       no_of_stacks = %s,
                       no_of_layers = %s,
                       flux_density = %s,
                       core_type = %s,
                       series_parallel = %s,
                       conductor_material = %s,
                       split = %s
                       WHERE project_name = %s"""

                cursor.execute(query, (
                    manual_design['core'],
                    manual_design['conductor'],
                    manual_design['condInParallel_t'],
                    manual_design['condInParallel_w'],
                    manual_design['no_of_stacks'],
                    manual_design['no_of_layers'],
                    manual_design['flux_density'],
                    manual_design['core_type'],
                    manual_design['series_parallel'],
                    manual_design['conductor_material'],
                    manual_design['split'],
                    project_name
                ))

                connection.commit()
                return cursor.rowcount
            except Exception as e:
                print(f"Exception updating manual design: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def get_manual_design(self, project_name):
        """Get a specific manual design by project name"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)

                query = "SELECT * FROM manual_designs WHERE project_name = %s"
                cursor.execute(query, (project_name,))
                return cursor.fetchone()
            except Exception as e:
                print(f"Exception getting manual design: {e}")
                return None
            finally:
                cursor.close()
                self.db.close()