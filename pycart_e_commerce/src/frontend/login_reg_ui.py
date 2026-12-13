import os, time
from backend.user_manager import *

# CLEAR THE TERMINAL DISPLAY.
def clear():
    os.system('cls' if os.name=='nt' else 'clear')

# ASK FOR LOGIN DETAILS AND CHECK THEM.
def login_interface():
    username = input('Enter your username: ').strip()
    password = input('Enter your password: ').strip()
    user_authorisation = login(username, password)
    return user_authorisation

# ASK FOR DETAILS AND CREATE A USER ACCOUNT.
def registeration_interface():
    username = input('Enter your username: ').strip()
    password = input('Enter your password: ').strip()
    user_registeration = register(username, password)
    return user_registeration

# SHOW LOGIN AND REGISTRATION OPTIONS UNTIL THE USER LOGS IN OR EXITS.
def u_main():
    while True:
        print("-"*10, "WELCOME TO PyCart E-Store", "-"*10)
        print("Please login/register to shop with us!\n")
        print("SELECT THE FOLLOWING OPTION: ")
        print("1: Login\n2: Register\n0: Exit")

        try:
            option = int(input(">>>: "))
        except ValueError:
            print("INVALID OPTION ENTERED")
            time.sleep(2)
            clear()
            continue
        
        clear()
        if option == 0:
            confirmation = input("Do you want to exit? (Y-Yes): ").upper().strip()
            if confirmation == 'Y':
                return {'message': "User exited the login process",
                        'data': None,
                        'status': False}

        elif option == 1:
            login_authentication = login_interface()
            print(login_authentication.get('message'))
            if login_authentication.get('status'):
                return {"message": "Authorised user successfully",
                        "data": login_authentication.get('data'),
                        "status": True}

        elif option == 2:
            registeration = registeration_interface()
            print(registeration.get('message'))
            if registeration.get('status'):
                print('Please login to access our shop!')
        else:
            print("INVALID OPTION ENTERED")

        time.sleep(2)
        clear()
