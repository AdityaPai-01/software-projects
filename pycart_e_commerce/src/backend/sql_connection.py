import mysql.connector as sqlcon

class sql_Connection:
    # OPEN A CONNECTION TO THE CONFIGURED MYSQL DATABASE.
    def __init__(self):
        try:
            self.connection = sqlcon.connect(
                host='localhost',
                username='root',
                password='yourpassword',
                database='e_commerce'
        )
        except sqlcon.Error as e:
            raise ConnectionError("Failed to connect to database: ",e) from e

    # RUN ONE DATABASE CHANGE AND SAVE IT.
    def execute(self, query, params):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            cursor.close()
            return {"message":"Query executed successfully",
                    "data": None,
                    "status": True}
        except Exception as e:
            self.connection.rollback()
            return {"message": f'Failed to execute query: {e}',
                    "data": None,
                    "status": False}

    # SAVE RELATED CHANGES TOGETHER, OR UNDO THEM ALL IF ONE FAILS.
    # IF GIVEN, CHECK THAT EACH CHANGE AFFECTED THE EXPECTED NUMBER OF ROWS.
    def execute_transaction(self, statements, expected_rowcounts=None):
        cursor = None
        try:
            cursor = self.connection.cursor()
            rowcounts = []

            for index, (query, params) in enumerate(statements):
                cursor.execute(query, params)
                rowcounts.append(cursor.rowcount)
                if (expected_rowcounts is not None and
                        cursor.rowcount != expected_rowcounts[index]):
                    raise RuntimeError(
                        f'Unexpected affected row count for statement {index + 1}: '
                        f'{cursor.rowcount}')
                
            self.connection.commit()
            return {"message": "Transaction committed successfully",
                    "data": rowcounts,
                    "status": True}
        except Exception as e:
            self.connection.rollback()
            return {"message": f'Transaction failed and was rolled back: {e}',
                    "data": None,
                    "status": False}
        finally:
            if cursor is not None:
                cursor.close()

    # RUN A READ QUERY AND RETURN ITS RESULTS.
    def fetch(self, query, params):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            return {"message": "data retrieved successfully",
                    "data": cursor.fetchall(),
                    "status": True}
        
        except Exception as e:
            self.connection.rollback()
            return {"message": f'data retrieval failed: {e}',
                    "data": None,
                    "status":False} 
