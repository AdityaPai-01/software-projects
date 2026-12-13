# E-Commerce console application

The application uses Python and MySQL. The database is `E_Commerce` and must
contain `userdata`, `bankdata`, `inventory`, and `transactions` tables.
Python's MySQL connector is required: `python -m pip install mysql-connector-python`.

Run the program from the `src` directory:

```powershell
python main.py
```

At startup, enter the MySQL host, port, username, and password when prompted.
Host and port can be left blank to use `localhost` and `3306`. The password
prompt does not display what you type.

After login, choose whether to shop. Product browsing asks for a category and
shows only products in that category. The cart is kept in memory; leaving
without checkout displays a warning and clears it.
