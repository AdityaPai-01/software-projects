from backend.sql_connection import sql_Connection

con = sql_Connection()
# KEPT TEMPORARILY FOR THE EXISTING REMOVAL FLOW, WHICH STILL USES A LIST.
usercart = []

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
        'SELECT i.product_name, i.product_category, sc.quantity, i.product_price '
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

# ITEM INDEX IS THE 1-BASED POSITION SHOWN IN THE CART.
# REMOVE AN ITEM OR PART OF ITS QUANTITY FROM THE TEMPORARY CART.
def remove_from_cart(item_index, quantity=None):
    if item_index < 1 or item_index > len(usercart):
        return 'Invalid cart item number'

    cart_item = usercart[item_index - 1]
    if quantity is None or quantity == cart_item[2]:
        usercart.pop(item_index - 1)
        return f'Removed {cart_item[1]} from cart!'
    if quantity < 1:
        return 'Enter a valid quantity'
    if quantity > cart_item[2]:
        return 'Cannot remove more than the quantity in the cart'

    cart_item[2] -= quantity
    return f'Removed {quantity} of {cart_item[1]} from cart!'
