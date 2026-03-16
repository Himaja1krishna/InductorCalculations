from database import Database

class InsulationCoordinationRepository:
    def __init__(self):
        self.db = Database()

    def insert_insulation_coordinations(self, user_id, project_name, data):
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()
                query = """select exists(select 1 form insulation_coordination_values where user_id = %s and project_name = %s)"""
                params = (
                    user_id,
                    project_name
                )
                cursor.execute(query, params)
                exists = cursor.fetchone()[0]
                if exists:
                    self.insert_insulation_coordinations_new(user_id, project_name, data)
                else:
                    self.update_insulation_coordinations(user_id, project_name, data)
                connection.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Exception inserting insulation coordinations: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def insert_insulation_coordinations_new(self, user_id, project_name, data):
        """Insert new insulation coordination values
        Args:
            user_id: User ID
            project_name: Project name (must be unique)
            data: Dictionary containing {
                'clearance': float,
                'creepage': float,
                'req_clearance_dist_op': float,
                'req_clearance_dist_iso': float
            }
        Returns:
            Inserted row ID or None if failed
        """
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()
                query = """INSERT INTO insulation_coordination_values 
                           (user_id, project_name, clearance, creepage, 
                            req_clearance_dist_op, req_clearance_dist_iso) 
                           VALUES (%s, %s, %s, %s, %s)"""
                params = (
                    user_id,
                    project_name,
                    data.get('clearance'),
                    data.get('creepage'),
                    data.get('req_Clearance_dist_iso'),
                    data.get('req_Clearance_dist_op')
                )
                cursor.execute(query, params)
                connection.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Exception inserting insulation coordinations: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def update_insulation_coordinations(self, user_id, project_name, data):
        """Update existing insulation coordination values
        Args:
            project_name: Project name to update
            data: Dictionary with fields to update {
                'clearance': float,
                'creepage': float,
                'req_clearance_dist_op': float,
                'req_clearance_dist_iso': float,
                'is_saved': int
            }
        Returns:
            Number of rows affected or None if failed
        """
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor()
                set_clauses = []
                params = []

                for field in ['clearance', 'creepage', 'req_clearance_dist_op',
                              'req_clearance_dist_iso']:
                    if field in data:
                        set_clauses.append(f"{field} = %s")
                        params.append(data[field])

                params.append(user_id)
                params.append(project_name)
                query = f"""UPDATE insulation_coordination_values 
                           SET {', '.join(set_clauses)}
                           WHERE user_id = %s and project_name = %s"""

                cursor.execute(query, params)
                connection.commit()
                return cursor.rowcount
            except Exception as e:
                print(f"Exception updating insulation coordinations: {e}")
                connection.rollback()
                return None
            finally:
                cursor.close()
                self.db.close()

    def get_insulation_coordinations(self, user_id, project_name):
        """Get insulation coordination values for a project
        Args:
            project_name: Project name to lookup
        Returns:
            Dictionary of values or None if not found
        """
        connection = self.db.connect()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                query = """SELECT * FROM insulation_coordination_values 
                           WHERE user_id = %s and project_name = %s"""
                cursor.execute(query, (project_name,))
                return cursor.fetchone()
            except Exception as e:
                print(f"Exception getting insulation coordinations: {e}")
                return None
            finally:
                cursor.close()
                self.db.close()
