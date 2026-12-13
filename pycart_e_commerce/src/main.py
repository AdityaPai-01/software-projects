import time

from frontend.consumer_ui import c_main
from frontend.login_reg_ui import u_main

if __name__ == "__main__":
    user_authentication = u_main()
    if user_authentication.get('status'):
        print(user_authentication.get('message'))
        time.sleep(2)
        c_main(user_authentication.get('status'), user_authentication.get('data'))
