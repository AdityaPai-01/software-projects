from backend.payments import *


# PROCESS A PAYMENT AFTER CHECKING THE ACCOUNT DETAILS.
def complete_payment(authentication_result, payment_method, payment_amount):
    if not authentication_result.get("Status"):
        print(authentication_result.get("message"))
        return {"message": authentication_result.get("message"), "data": None, "status": False}

    sender_credentials = {
        "method": payment_method,
        "credential": authentication_result["data"]["credential"],
        "user_id": authentication_result["data"]["user_id"],
        "username": authentication_result["data"]["username"],
    }
    result = process_transaction(
        {"credential": "pistore_online@bank" if payment_method == "U" else "pistore_online"},
        payment_amount,
        sender_credentials,
    )
    print(result.get("message"))
    return result


# ASK FOR UPI DETAILS AND SUBMIT THE PAYMENT.
def upi_payment(payment_amount):
    upi_id = input("Enter your UPI ID: ").strip()
    upi_pin = input("Enter your UPI PIN: ").strip()
    authentication_result = upi_authentication(upi_id, upi_pin)
    return complete_payment(authentication_result, "U", payment_amount)


# ASK FOR BANKING LOGIN DETAILS AND SUBMIT THE PAYMENT.
def net_banking_payment(payment_amount):
    username = input("Enter your net banking username: ").strip()
    password = input("Enter your net banking password: ").strip()
    authentication_result = net_bank_authentication(username, password)
    return complete_payment(authentication_result, "N", payment_amount)


# SHOW PAYMENT OPTIONS AND RETURN THE RESULT OF THE CHOSEN METHOD.
def payment_gateway(payment_amount):
    methods = ["Net Banking", "UPI"]
    print("YOU HAVE FOLLOWING PAYMENT METHODS:")
    for i, method in enumerate(methods, start=1):
        print(f"{i}. {method}")
    print("0. Exit")

    while True:
        try:
            option = int(input("Enter your payment method: "))
        except ValueError:
            print("Enter a valid option")
            continue

        if option == 0:
            confirmation = input("Stop payment process? Y/N: ").strip().upper()
            if confirmation == "Y":
                print("PAYMENT FAILED: User cancelled payment")
                return {"message": "User cancelled payment", "data": None, "status": False}
        elif option == 1:
            return net_banking_payment(payment_amount)
        elif option == 2:
            return upi_payment(payment_amount)
        else:
            print("Enter a valid option")
