import os, time
from backend.consumer import *
from frontend.payments_ui import payment_gateway

main_options = {1:"Add product in cart",2:"Remove product from cart",3:"Show Cart",4:"Show Items", 5:"Proceed to checkout", 6:"Exit"}

# CLEAR THE TERMINAL DISPLAY.
def clear():
    os.system('cls' if os.name=='nt' else 'clear')

# ASK THE USER TO PICK A CATEGORY.
def choose_category(categories):
    while True:
        clear()
        print("CATEGORIES AVAILABLE:")
        for i, category in enumerate(categories, start=1):
            print(f"{i}.{category[0]}")
        print("0.Cancel")
        try:
            category_number = int(input("Select category number: "))
        except ValueError:
            print("SELECT APPROPRIATE CATEGORY NUMBER!")
            time.sleep(2)
            continue

        if category_number == 0:
            return None
        if 1 <= category_number <= len(categories):
            return categories[category_number - 1][0]

        print("SELECT APPROPRIATE CATEGORY NUMBER!")
        time.sleep(2)


# SHOW PRODUCT DETAILS OR AN ERROR MESSAGE.
def display_items(items):
    if not isinstance(items, dict) or not items.get("status"):
        message = items.get("message") if isinstance(items, dict) else items
        print(message or "Unable to retrieve items.")
        return

    if not items["data"]:
        print("No items available in this category.")
        return

    print(f"{'Index':<8}{'Name':<20}{'Category':<20}{'Quantity':<20}{'Price':<20}")
    for i, product in enumerate(items["data"], start=1):
        print(f"{i:<8}{product[1]:<20}{product[0]:<20}{product[3]:<20}${product[2]:<20}")


# LET THE USER BROWSE PRODUCTS BY CATEGORY.
def show_items():
    categories = get_categories()
    if not isinstance(categories, list):
        print(categories)
        return
    if not categories:
        print("No categories available.")
        return

    while True:
        clear()
        category = choose_category(categories)
        if category is None:
            return

        clear()
        print(f"ITEMS IN CATEGORY: {category}")
        display_items(get_items(category))
        input("Press Enter to choose another category...")

# SHOW THIS USER'S CART AND RETURN THE TOTAL.
def show_cart(user_id):
    complete_total = 0
    cart_result = get_cart(user_id)
    if not cart_result.get('status'):
        print(cart_result.get('message'))
        return None
    cart_items = cart_result.get('data') or []
    if not cart_items:
        print("Your cart is empty")
        return None
    print("YOUR CART: ")
    print(f"{'Index':<8}{'Name':<20}{"Category":<20}{'Quantity':<20}{'Price':<20}{'Total':<20}")
    for i, pd in enumerate(cart_items):
        subtotal = pd[2] * pd[3]
        print(f"{i+1:<8}{pd[0]:<20}{pd[1]:<20}{pd[2]:<20}${pd[3]:<20}${subtotal:<20}")
        complete_total += subtotal
    print(f"Grand total: ${complete_total}")
    input(">>>:")
    return complete_total


# ASK FOR A PRODUCT AND QUANTITY, THEN ADD IT TO THE CART.
def add_item(user_id):
    categories = get_categories()
    if not isinstance(categories, list):
        print(categories)
        return
    if not categories:
        print("No categories available.")
        return

    category = choose_category(categories)
    if category is None:
        return

    items = get_items(category)
    if not isinstance(items, dict) or not items.get("status"):
        display_items(items)
        return
    if not items["data"]:
        display_items(items)
        return

    clear()
    print(f"ITEMS IN CATEGORY: {category}")
    display_items(items)

    try:
        product_number = int(input("Enter product number: "))
        if product_number < 1 or product_number > len(items["data"]):
            print("ENTER VALID PRODUCT NUMBER")
            return
    except ValueError:
        print("ENTER VALID PRODUCT NUMBER")
        return

    try:
        quantity = int(input("Enter product quantity: "))
        if quantity <= 0:
            print("ENTER VALID QUANTITY")
            return
    except ValueError:
        print("ENTER VALID QUANTITY")
        return

    selected_item = items["data"][product_number - 1]
    item_details = {
        "p_product_id": selected_item[4],
        "p_quantity": quantity,
    }
    print(add_to_cart(user_id, item_details))

# ASK WHICH PERSISTED CART ITEM AND QUANTITY TO REMOVE.
def remove_item(user_id):
    cart_result = get_cart(user_id)
    if not cart_result.get('status'):
        print(cart_result.get('message'))
        return
    cart_items = cart_result.get('data') or []
    if not cart_items:
        print("Your cart is empty")
        return

    print("YOUR CART:")
    for i, item in enumerate(cart_items, start=1):
        print(f"{i}. {item[0]} ({item[1]}) - Quantity: {item[2]}")
    try:
        item_index = int(input("Enter cart item number to remove: "))
    except ValueError:
        print("ENTER A VALID CART ITEM NUMBER")
        return
    if item_index < 1 or item_index > len(cart_items):
        print("Invalid cart item number")
        return

    quantity = input("Enter quantity to remove, or A to remove all: ").strip()
    if quantity.lower() in ("a", "all"):
        print(remove_from_cart(user_id, item_index))
        return
    try:
        quantity = int(quantity)
    except ValueError:
        print("ENTER A VALID QUANTITY")
        return
    print(remove_from_cart(user_id, item_index, quantity))

# SHOW THE CART AND RETURN THE AMOUNT TO PAY.
def checkout(user_id):
    return show_cart(user_id)
        
# RUN THE SHOPPING MENU FOR THE SIGNED-IN USER.
def c_main(condition, user_id):
    while condition:
        clear()
        print("-"*10,"WELCOME TO PyCart E-STORE","-"*10)
        print("Please select your option: ")
        for ind, opt in main_options.items():
            print(f"{ind}: {opt}")

        try:
            option = int(input(">>: ").upper())
            clear()
            if option == 1:
                add_item(user_id)
            elif option == 2:
                remove_item(user_id)
            elif option == 3:
                show_cart(user_id)
            elif option == 4:
                show_items()
            elif option == 5:
                payment_amount = checkout(user_id)
                if payment_amount is not None:
                    payment_result = payment_gateway(payment_amount)
                    if payment_result and payment_result.get('status'):
                        clear_result = clear_cart(user_id)
                        if clear_result.get('status'):
                            print("Thank you for shopping with us today!")
                            print("Your cart has been cleared.")
                        else:
                            print("Payment succeeded, but the cart could not be cleared:")
                            print(clear_result.get('message'))
            elif option == 6:
                confirmation = input('Do you want to exit the interface?(Y-Yes): ').upper().strip()
                if confirmation == "Y":
                    break
            else:
                print("ENTER A VALID OPTION")
            time.sleep(2)
        except ValueError:
            clear()
            print("ENTER A VALID OPTION!")
            time.sleep(2)

