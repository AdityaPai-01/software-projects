from backend.sql_connection import sql_Connection

con = sql_Connection()

# CHECK THE LOGIN DETAILS AND RETURN THE USER ID IF THEY MATCH.
def login(username: str, password: str):
    user_validty_query = "SELECT * FROM userdata WHERE username = %s"
    user_data_fetch = con.fetch(user_validty_query, (username,))

    if not user_data_fetch.get('status'):
        return {"message": user_data_fetch.get('message'),
                "data": None,
                "status": False}

    if not user_data_fetch.get('data'):
        return {"message": "User not found.",
                "data": None,
                "status": False}

    user_data = user_data_fetch.get("data")[0]
    if user_data[2] != password:
         return {"message": "invalid password",
                 "data": None,
                 "status": False}

    return {"message": "user authenticated successfully",
            "data": user_data[0], # RETURNS THE SIGNED-IN USER'S ID.
            "status": True}

# CREATE A USER ACCOUNT IF THE USERNAME IS AVAILABLE.
def register(username: str, password: str):
    user_validty_query = "SELECT * FROM userdata WHERE username = %s"
    user_data_fetch = con.fetch(user_validty_query, (username,))

    if not user_data_fetch.get('status'):
        return {'message': f"COULD NOT VALIDATE USERNAME: {user_data_fetch.get('message')}",
                'data': None,
                'status': False}

    if user_data_fetch.get('data'):
        return {'message': 'User already exists',
                'data': None,
                'status': False}

    user_insert_query = "INSERT INTO userdata (username, password) VALUES (%s, %s)"
    user_insert = con.execute(user_insert_query, (username, password))

    if not user_insert.get("status"):
        return {'message': f"FAILED TO REGISTER THE USER: {user_insert.get('message')}",
                'data': None,
                'status': False}

    return {'message': 'User has been registered successfully!',
            'data': None,
            'status': True}
