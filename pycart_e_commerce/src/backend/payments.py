from backend.sql_connection import sql_Connection

con = sql_Connection()


# CHECK THE UPI PIN AND RETURN THE ACCOUNT'S NON-SECRET DETAILS.
def upi_authentication(upi_id, upi_pin):
    query = 'SELECT user_id, username, upi_pin FROM bankdata WHERE upi_id = %s'
    result = con.fetch(query, (upi_id,))

    if not result.get('status'):
        return {"message": result.get("message"), "data": None, 'Status': False}
    if not result.get('data'):
        return {"message": 'User not found', "data": None, 'Status': False}

    user_id, username, stored_pin = result['data'][0]
    if str(stored_pin).strip() != str(upi_pin).strip():
        return {"message": 'Invalid pin entered!', "data": None, 'Status': False}

    return {
        "message": 'Successfully Authenticated',
        "data": {
            'user_id': user_id,
            'username': username,
            'method_token': 'U',
            'credential': upi_id,
        },
        'Status': True,
    }


# CHECK THE BANKING LOGIN AND RETURN THE ACCOUNT DETAILS.
def net_bank_authentication(username, password):
    query = 'SELECT user_id, password FROM bankdata WHERE username = %s'
    result = con.fetch(query, (username,))

    if not result.get('status'):
        return {"message": result.get("message"), "data": None, 'Status': False}
    if not result.get('data'):
        return {"message": 'User not found', "data": None, 'Status': False}

    user_id, stored_password = result['data'][0]
    if stored_password != password:
        return {"message": 'Invalid password entered!', "data": None, 'Status': False}

    return {
        "message": 'Successfully Authenticated',
        "data": {
            'user_id': user_id,
            'username': username,
            'method_token': 'N',
            'credential': username,
        },
        'Status': True,
    }


# FIND THE RECEIVER'S USER ID AND USERNAME USING THE PAYMENT METHOD.
def get_receiver_credentials(payment_method, credential):
    if payment_method == 'U':
        query = 'SELECT user_id, username FROM bankdata WHERE upi_id = %s'
    elif payment_method == 'N':
        query = 'SELECT user_id, username FROM bankdata WHERE username = %s'
    else:
        return {"message": 'Invalid payment method', "data": None, "status": False}

    result = con.fetch(query, (credential,))
    if not result.get('status'):
        return {"message": result.get('message'), "data": None, "status": False}
    if not result.get('data'):
        return {"message": 'Receiver account not found', "data": None, "status": False}

    user_id, username = result['data'][0]
    return {
        "message": 'Receiver account retrieved successfully',
        "data": {'user_id': user_id, 'username': username, 'credential': credential},
        "status": True,
    }


# SAVE A PAYMENT RECORD AND RETURN WHETHER THE DATABASE WRITE WORKED.
def _record_transaction(user_id, sender_username, receiver_username,
                        payment_method, payment_amount, payment_status):
    query = (
        'INSERT INTO transactiondata '
        '(user_id, sender_username, receiver_username, payment_method, '
        'payment_amount, payment_status) VALUES (%s, %s, %s, %s, %s, %s)'
    )
    return con.execute(query, (
        user_id, sender_username, receiver_username, payment_method,
        payment_amount, payment_status))


# SAVE BOTH BALANCE CHANGES AND THE SUCCESS RECORD TOGETHER, OR UNDO THEM ALL.
def process_transaction(receiver_credentials: dict, payment_amount: float,
                        sender_credentials: dict):
    
    method = sender_credentials.get('method')
    sender_credential = sender_credentials.get('credential')
    sender_user_id = sender_credentials.get('user_id')
    sender_username = sender_credentials.get('username')

    if payment_amount <= 0:
        return {'message': 'Payment amount must be greater than zero',
                'data': None, 'status': False}

    if method == 'U':
        sender_query = (
            'SELECT user_id, username, account_balance '
            'FROM bankdata WHERE upi_id = %s')
    elif method == 'N':
        sender_query = (
            'SELECT user_id, username, account_balance '
            'FROM bankdata WHERE username = %s')
    else:
        return {'message': 'Invalid payment method', 'data': None, 'status': False}

    sender_result = con.fetch(sender_query, (sender_credential,))
    if not sender_result.get('status'):
        return {'message': sender_result.get('message'), 'data': None, 'status': False}
    if not sender_result.get('data'):
        return {'message': 'Sender account not found', 'data': None, 'status': False}

    sender_row = sender_result['data'][0]
    sender_user_id, sender_username, balance = sender_row
    if sender_credentials.get('user_id') != sender_user_id:
        return {'message': 'Sender authentication no longer matches the account',
                'data': None, 'status': False}

    receiver_result = get_receiver_credentials(method, receiver_credentials.get('credential'))
    if not receiver_result.get('status'):
        return {'message': receiver_result.get('message'), 'data': None, 'status': False}
    receiver_username = receiver_result['data']['username']

    if payment_amount > balance:
        record_result = _record_transaction(
            sender_user_id, sender_username, receiver_username, method,
            payment_amount, False)
        message = 'Not enough balance in your account'
        if not record_result.get('status'):
            message += f"; failed to record transaction: {record_result.get('message')}"
        return {'message': message, 'data': None, 'status': False}

    sender_update_query = (
        'UPDATE bankdata SET account_balance = account_balance - %s '
        'WHERE user_id = %s AND account_balance >= %s')
    receiver_update_query = (
        'UPDATE bankdata SET account_balance = account_balance + %s '
        'WHERE user_id = %s')
    transaction_query = (
        'INSERT INTO transactiondata '
        '(user_id, sender_username, receiver_username, payment_method, '
        'payment_amount, payment_status) VALUES (%s, %s, %s, %s, %s, %s)')
    statements = [
        (sender_update_query, (payment_amount, sender_user_id, payment_amount)),
        (receiver_update_query, (payment_amount, receiver_result['data']['user_id'])),
        (transaction_query, (
            sender_user_id, sender_username, receiver_username, method,
            payment_amount, True)),
    ]

    
    transaction_result = con.execute_transaction(
        statements, expected_rowcounts=[1, 1, 1])

    if transaction_result.get('status'):
        return {'message': 'Transaction completed successfully',
                'data': None, 'status': True}

    # THE PAYMENT WAS UNDONE, SO SAVE THE FAILED ATTEMPT SEPARATELY.
    failed_record = _record_transaction(
        sender_user_id, sender_username, receiver_username, method,
        payment_amount, False)
    message = transaction_result.get('message')
    if not failed_record.get('status'):
        message += f"; failed to record failed transaction: {failed_record.get('message')}"
    return {'message': message, 'data': None, 'status': False}
