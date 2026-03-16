from database import Database

class Suggestions_repo:
    def __init__(self, database=None):
        self.db = Database()

    def insert_suggestions_new(self, user_id, project_name, suggestion_inputs):
        """Insert new suggestions row."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            for i in range(0, len(suggestion_inputs['turns_temp'])):
                sql = """INSERT INTO suggestions
                                     (user_id, project_name, suggestion_id, no_of_turns, Bmax, Rqd_window_height)
                                     VALUES (%s, %s, %s, %s, %s, %s)"""

                values = (
                    user_id,
                    project_name,
                    i,
                    suggestion_inputs.get("turns_temp")[i],
                    suggestion_inputs.get("Bmax_temp")[i],
                    suggestion_inputs.get("sug")[i],
                )

                cursor.execute(sql, values)
                connection.commit()
            print("Inserted successfully.")
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()

    def insert_suggestions_update(self, user_id, project_name, suggestion_inputs):
        """Update existing suggestions row."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            for i in range(0, len(suggestion_inputs['turns_temp'])):
                sql = """UPDATE suggestions
                                     SET no_of_turns = %s,
                                         Bmax = %s,
                                         Rqd_window_height = %s
                                     WHERE user_id = %s AND project_name = %s AND suggestion_id = %s"""

                values = (
                    suggestion_inputs.get("turns_temp")[i],
                    suggestion_inputs.get("Bmax_temp")[i],
                    suggestion_inputs.get("sug")[i],
                    i,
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

    def get_suggestions_dict(self, user_id, project_name):
        """Fetch suggestions as dictionary for given user_id & project_name."""
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = """SELECT suggestion_id, no_of_turns, Bmax, Rqd_window_height
                     FROM suggestions
                     WHERE user_id = %s AND project_name = %s"""

            cursor.execute(sql, (user_id, project_name))
            rows = cursor.fetchall()
            return [list(row) for row in rows] if rows else None
        except Exception as err:
            print(f"Error: {err}")
            return None
        finally:
            cursor.close()
            self.db.close()

    def insert_suggestions(self, user_id, project_name, suggestion_inputs):
        """
        Check if row exists → update, else insert new.
        """
        connection = self.db.connect()
        cursor = connection.cursor()
        try:
            sql = "SELECT id FROM suggestions WHERE user_id = %s AND project_name = %s"
            cursor.execute(sql, (user_id, project_name))
            exists = cursor.fetchone()

            if exists:
                self.insert_suggestions_update(user_id, project_name, suggestion_inputs)
            else:
                self.insert_suggestions_new(user_id, project_name, suggestion_inputs)
        except Exception as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            self.db.close()
