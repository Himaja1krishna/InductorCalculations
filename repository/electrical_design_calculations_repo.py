from database import Database

class ElectricalDesignCalculationsRepo:
    def __init__(self):
        self.db = Database()

    def insert_design_calculation(self, project_name, calculation_data):
        """Insert a new design calculation record"""
        connection = self.db.connect()
        if connection:
            cursor = None
            try:
                cursor = connection.cursor(dictionary=True)

                # Prepare columns and values
                columns = ['project_name'] + list(calculation_data.keys())
                values = [project_name] + list(calculation_data.values())

                # Create placeholders (%s for each value)
                placeholders = ', '.join(['%s'] * len(values))

                # Build the query
                query = f"INSERT INTO design_calculations_repo ({', '.join(columns)}) VALUES ({placeholders})"

                # Execute with parameters
                cursor.execute(query, values)
                connection.commit()
                return cursor.lastrowid

            except Exception as e:
                print(f"Exception inserting design calculation: {e}")
                connection.rollback()
                return None

    def update_design_calculation(self, user_id, project_name, calculation_data):
        """Update an existing design calculation record"""
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()

                # Prepare the SET part of the query
                set_clause = ', '.join([f"{key} = %s" for key in calculation_data.keys()])
                query = f"UPDATE design_calculations_repo SET {set_clause} WHERE user_id = %s AND project_name = %s"

                # Execute with parameters
                cursor.execute(query, list(calculation_data.values()) + [user_id, project_name])
                connection.commit()
                return cursor.rowcount
            except Exception as e:
                print(f"Exception updating design calculation: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def get_design_calculation(self, user_id, project_name):
        """Get a specific design calculation record"""
        connection = self.db.connect()
        if connection:
            cursor = None
            try:
                cursor = connection.cursor(dictionary=True)
                query = "SELECT * FROM design_calculations_repo WHERE user_id = %s and project_name = %s"

                # Pass parameters as a tuple (comma after project_name makes it a tuple)
                cursor.execute(query, (user_id,project_name,))  # Note the comma!

                return cursor.fetchone()
            except Exception as e:
                print(f"Exception getting design calculation: {e}")
                return None
            finally:
                cursor.close()
                self.db.close()
