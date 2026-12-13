from backend.sql_connection import sql_Connection

con = sql_Connection()

# RETURN THE DISTINCT PRODUCT CATEGORIES FROM INVENTORY.
def get_categories():
    result: dict = con.fetch('SELECT DISTINCT product_category FROM inventory', None)
    if result.get('status'):
        return result.get('data')
    return result.get('message')

# RETURN THE PRODUCTS AND DISPLAY DETAILS FOR ONE CATEGORY.
def get_items(category):
    query = ('SELECT product_category, product_name, product_price, '
             'product_quantity, product_id FROM inventory '
             'WHERE product_category = %s')
    result = con.fetch(query, (category,))
    if result.get('status'):
        return {"message": None, "data":result.get('data'), "status": True  }
    return {"message": result.get('message'), "data": None, "status": False}

# INPUT: PRODUCT ID AND QUANTITY; USER ID COMES FROM THE SIGNED-IN SESSION.
# CHECK STOCK, THEN ADD A PRODUCT OR INCREASE ITS CART QUANTITY.
def add_to_cart(user_id, params: dict):
    product_id = params.get('p_product_id')
    quantity = params.get('p_quantity')
    if user_id is None or isinstance(user_id, bool):
        return 'A valid authenticated user is required'
    if not isinstance(product_id, int) or isinstance(product_id, bool) or product_id <= 0:
        return 'Enter a valid product ID'
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return 'Enter a valid quantity'

    inventory_result = con.fetch(
        'SELECT product_quantity FROM inventory WHERE product_id = %s',
        (product_id,))
    if not inventory_result.get('status'):
        return inventory_result.get('message')
    if not inventory_result.get('data'):
        return 'Product not found'

    cart_result = con.fetch(
        'SELECT quantity FROM shoppingcart WHERE user_id = %s AND product_id = %s',
        (user_id, product_id))
    if not cart_result.get('status'):
        return cart_result.get('message')
    cart_quantity = cart_result['data'][0][0] if cart_result['data'] else 0
    if cart_quantity + quantity > inventory_result['data'][0][0]:
        return 'Number of products are not enough'

    result = con.execute(
        'INSERT INTO shoppingcart (user_id, product_id, quantity) '
        'VALUES (%s, %s, %s) '
        'ON DUPLICATE KEY UPDATE quantity = quantity + VALUES(quantity)',
        (user_id, product_id, quantity))
    if not result.get('status'):
        return result.get('message')
    return 'Updated cart successfullly!' if cart_quantity else 'Added to cart!'


# RETURN THE USER'S CART WITH PRODUCT DETAILS.
def get_cart(user_id):
    if user_id is None or isinstance(user_id, bool):
        return {'message': 'A valid authenticated user is required',
                'data': None, 'status': False}
    query = (
        'SELECT i.product_name, i.product_category, sc.quantity, i.product_price, '
        'sc.product_id '
        'FROM shoppingcart AS sc '
        'JOIN inventory AS i ON i.product_id = sc.product_id '
        'WHERE sc.user_id = %s ORDER BY i.product_id'
    )
    return con.fetch(query, (user_id,))


# DELETE ALL CART ITEMS BELONGING TO THIS USER.
def clear_cart(user_id):
    if user_id is None or isinstance(user_id, bool):
        return {'message': 'A valid authenticated user is required',
                'data': None, 'status': False}
    return con.execute(
        'DELETE FROM shoppingcart WHERE user_id = %s',
        (user_id,))

# ITEM INDEX IS THE 1-BASED POSITION SHOWN IN THE SIGNED-IN USER'S CART.
# DELETE THE ROW OR DECREASE ITS PERSISTED QUANTITY.
def remove_from_cart(user_id, item_index, quantity=None):
    if user_id is None or isinstance(user_id, bool):
        return 'A valid authenticated user is required'
    if not isinstance(item_index, int) or isinstance(item_index, bool) or item_index < 1:
        return 'Invalid cart item number'
    if quantity is not None and (
            not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1):
        return 'Enter a valid quantity'

    cart_result = get_cart(user_id)
    if not cart_result.get('status'):
        return cart_result.get('message')
    cart_items = cart_result.get('data') or []
    if item_index > len(cart_items):
        return 'Invalid cart item number'

    cart_item = cart_items[item_index - 1]
    product_name, current_quantity, product_id = cart_item[0], cart_item[2], cart_item[4]
    if quantity is not None and quantity > current_quantity:
        return 'Cannot remove more than the quantity in the cart'

    if quantity is None or quantity == current_quantity:
        statements = [(
            'DELETE FROM shoppingcart WHERE user_id = %s AND product_id = %s',
            (user_id, product_id))]
        result = con.execute_transaction(statements, expected_rowcounts=[1])
        if not result.get('status'):
            return result.get('message')
        return f'Removed {product_name} from cart!'

    statements = [(
        'UPDATE shoppingcart SET quantity = quantity - %s '
        'WHERE user_id = %s AND product_id = %s AND quantity >= %s',
        (quantity, user_id, product_id, quantity))]
    result = con.execute_transaction(statements, expected_rowcounts=[1])
    if not result.get('status'):
        return result.get('message')
    return f'Removed {quantity} of {product_name} from cart!'
