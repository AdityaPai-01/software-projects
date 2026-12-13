# PyCart – E-Commerce and Payment Management System

PyCart is a command-line e-commerce application developed as a Class 12 group project. We built it to explore the backend systems behind online shopping: Python application logic, relational data storage, authentication, cart operations, and a simulated payment flow. The project emphasizes how separate modules communicate with a MySQL database rather than developing a graphical storefront.

The application connects product browsing and a user-specific persistent cart to a simulated payment process. It uses existing bank records in the database; it does not connect to a bank or payment gateway. Developing the project provided practical experience with modular programming, SQL operations, and the design of a small multi-layer application.

## Project Objectives

- Understand backend functions commonly needed by e-commerce applications.
- Apply Python programming to authentication, shopping, and payment operations.
- Use MySQL for persistent storage and relational data management.
- Separate terminal presentation, application logic, and database access into modules.
- Connect cart checkout to a simulated payment process and transaction history.

## Technologies

| Technology | Purpose |
|---|---|
| Python (project context: 3.14) | CLI, application logic, and database operations. |
| MySQL 8.0 (project context) | Persistent storage for users, products, carts, bank accounts, and transactions. |
| MySQL Connector/Python (`mysql.connector`) | Connects Python modules to MySQL. |
| Command-line interface | Collects credentials and user choices and displays results. |

The only external Python dependency found in the source is `mysql-connector-python`.

## Features

### Accounts and product browsing

- Register a username and password and log in using records in `userdata`.
- Browse inventory by category and view product names, available quantities, and prices.
- Add products to the signed-in user’s database-backed cart. The application checks the requested quantity against inventory stock.
- Remove a selected cart item completely or reduce its persisted quantity by a specified amount.
- View cart contents and calculate a displayed total from quantity and product price.

### Simulated checkout

- Choose net banking or UPI and authenticate against an existing `bankdata` record.
- Resolve the configured store receiver account and process balance changes in MySQL.
- Record successful and unsuccessful payment attempts in `transactiondata`.
- On successful payment, clear the signed-in user’s cart.
- Exit from the login or shopping menus.

The payment code commits the sender debit, receiver credit, and successful transaction record together. If that operation fails, it rolls those changes back and attempts to record a failed transaction.

## System Architecture

The terminal UI calls backend functions, which use the shared database connection module to issue parameterized SQL queries. MySQL stores the application records. The payment UI collects payment credentials and invokes payment logic; it does not connect to an external payment service.

```mermaid
flowchart TD
    User[User] --> UI[CLI presentation: login, shopping, payment]
    UI --> Auth[User authentication]
    UI --> Shop[Product and cart logic]
    UI --> Pay[Simulated payment logic]
    Auth --> DBAccess[SQL connection and query operations]
    Shop --> DBAccess
    Pay --> DBAccess
    DBAccess --> DB[(MySQL database)]
```

## Project Structure

```text
src/
├── main.py
├── backend/
│   ├── __init__.py
│   ├── consumer.py
│   ├── payments.py
│   ├── sql_connection.py
│   └── user_manager.py
└── frontend/
    ├── consumer_ui.py
    ├── login_reg_ui.py
    └── payments_ui.py
readme.md
```

| File / Module | Responsibility |
|---|---|
| `src/main.py` | Starts authentication and, after successful login, the shopping menu. |
| `src/frontend/login_reg_ui.py` | Displays login and registration options and collects credentials. |
| `src/frontend/consumer_ui.py` | Displays product categories, cart, shopping menu, and checkout flow. |
| `src/frontend/payments_ui.py` | Collects net banking or UPI credentials and starts payment processing. |
| `src/backend/user_manager.py` | Checks and creates e-commerce user records in `userdata`. |
| `src/backend/consumer.py` | Reads categories and products, adds, views, and removes persistent cart entries, and clears a cart. |
| `src/backend/payments.py` | Authenticates existing bank accounts, updates balances, resolves the store receiver, and records transactions. |
| `src/backend/sql_connection.py` | Opens the MySQL connection and provides query, change, and transactional operations. |
| `src/backend/__init__.py` | Python package marker; currently empty. |

No dependency manifest or SQL setup file is present in the project directory.

## Database Design and Schema

The database contains exactly five tables. All use InnoDB, `utf8mb4`, and the verified collation `utf8mb4_0900_ai_ci`. The table definitions below reproduce the supplied `SHOW CREATE TABLE` details, omitting only the instance-specific `AUTO_INCREMENT = n` table counters.

### `userdata`

Stores e-commerce login accounts. `user_id` is the auto-incrementing primary key. Username and password may be NULL and have no declared defaults or uniqueness constraints.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `user_id` | `INT` | NOT NULL, AUTO_INCREMENT, PRIMARY KEY | E-commerce account identifier. |
| `username` | `VARCHAR(100)` | NULL allowed; default NULL | Login username. |
| `password` | `VARCHAR(100)` | NULL allowed; default NULL | Login password as currently stored by the application. |

### `bankdata`

Stores simulated bank accounts, independently of e-commerce identities. `upi_pin` and `upi_id` are both unique. The supplied DDL names the unique index on `upi_pin` as `card_number`; the indexed column is still `upi_pin`.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `user_id` | `INT` | NOT NULL, AUTO_INCREMENT, PRIMARY KEY | Simulated bank account identifier. |
| `username` | `VARCHAR(100)` | NOT NULL | Net banking username. |
| `password` | `VARCHAR(50)` | NOT NULL | Net banking password. |
| `account_balance` | `DECIMAL(10,2)` | NOT NULL | Simulated account balance. |
| `upi_pin` | `INT` | NOT NULL, UNIQUE KEY `card_number` | UPI PIN; unique in this schema. |
| `upi_id` | `VARCHAR(50)` | NOT NULL, UNIQUE KEY `upi_id` | UPI identifier. |

### `inventory`

Stores products and available stock. Prices use `DECIMAL(5,2)`. No CHECK constraint is declared on stock or price in the supplied definition.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `product_id` | `INT` | NOT NULL, AUTO_INCREMENT, PRIMARY KEY | Product identifier. |
| `product_category` | `VARCHAR(100)` | NOT NULL | Category used for browsing. |
| `product_name` | `VARCHAR(100)` | NOT NULL | Display name. |
| `product_price` | `DECIMAL(5,2)` | NOT NULL | Unit price. |
| `product_quantity` | `INT` | NOT NULL | Available stock checked when adding to cart. |

### `transactiondata`

Stores simulated payment attempts. `user_id` refers to the bank account that sent the payment, not the e-commerce account.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `transaction_id` | `INT` | NOT NULL, AUTO_INCREMENT, PRIMARY KEY | Transaction record identifier. |
| `user_id` | `INT` | NOT NULL, indexed, FOREIGN KEY to `bankdata.user_id` | Sender bank account identifier. No ON DELETE action is specified. |
| `sender_username` | `VARCHAR(50)` | NOT NULL | Sender account username at payment time. |
| `receiver_username` | `VARCHAR(50)` | NOT NULL | Receiver username at payment time. |
| `payment_method` | `VARCHAR(30)` | NOT NULL | Method code used by the payment flow (`N` or `U`). |
| `payment_amount` | `DECIMAL(10,2)` | NOT NULL, CHECK `payment_amount > 0` | Amount recorded for the attempt. |
| `payment_status` | `TINYINT(1)` | NOT NULL, DEFAULT `0` | Payment result: `0` unsuccessful, `1` successful. |

### `shoppingcart`

Stores one row per user and product. Its composite primary key prevents duplicate rows for the same pair; the application increments the existing quantity on duplicate key.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `user_id` | `INT` | NOT NULL, part of composite PRIMARY KEY, FOREIGN KEY to `userdata.user_id` ON DELETE CASCADE | E-commerce user who owns the cart row. |
| `product_id` | `INT` | NOT NULL, part of composite PRIMARY KEY, FOREIGN KEY to `inventory.product_id` ON DELETE CASCADE | Product in the cart. |
| `quantity` | `INT` | NOT NULL, DEFAULT `1`, CHECK `quantity > 0` | Number of units in this cart row. |

### Relationships and ER diagram

- `shoppingcart.user_id` references `userdata.user_id`; deleting a user cascades to that user’s cart rows.
- `shoppingcart.product_id` references `inventory.product_id`; deleting a product cascades to its cart rows.
- `shoppingcart` has a composite primary key (`user_id`, `product_id`).
- `transactiondata.user_id` references `bankdata.user_id`; the supplied foreign key defines no cascading deletion action.
- There is no foreign key between `userdata` and `bankdata`; matching numeric IDs across those tables do not imply the same person.
- No additional CHECK constraints or UNIQUE constraints are defined beyond those stated in the table descriptions.

```mermaid
erDiagram
    userdata ||--o{ shoppingcart : "user_id; ON DELETE CASCADE"
    inventory ||--o{ shoppingcart : "product_id; ON DELETE CASCADE"
    bankdata ||--o{ transactiondata : "user_id"
    userdata {
        int user_id PK
        varchar username
        varchar password
    }
    inventory {
        int product_id PK
        varchar product_category
        varchar product_name
        decimal product_price
        int product_quantity
    }
    shoppingcart {
        int user_id PK, FK
        int product_id PK, FK
        int quantity
    }
    bankdata {
        int user_id PK
        varchar username UK
        varchar password
        decimal account_balance
        int upi_pin UK
        varchar upi_id UK
    }
    transactiondata {
        int transaction_id PK
        int user_id FK
        decimal payment_amount
        tinyint payment_status
    }
```

The ER diagram shows the verified foreign keys and the independent account entities. In the `bankdata` entity, `username` is not marked unique: only `upi_pin` and `upi_id` have unique constraints in the supplied DDL.

## Demonstration Data

All records below are fictional and intended only for a local demonstration. The dataset has three e-commerce users, four products, four bank accounts (including the store receiver), four cart entries, and three transaction records. E-commerce and bank IDs are separately generated; the same ID values are not a relationship. The table shown in the schema uses `TINYINT(1)` and the SQL inserts use explicit `0`/`1` status values.

The login code compares submitted passwords and UPI PINs directly with stored values. These sample credentials are deliberately simple demonstration-only values; do not reuse personal credentials.

| Table | Sample rows (key values) |
|---|---|
| `userdata` | `(1, demo_ava, cartpass1)`; `(2, demo_ben, cartpass2)`; `(3, demo_chen, cartpass3)` |
| `inventory` | `(1, Books, Notebook, 4.50, 20)`; `(2, Stationery, Pen Set, 8.25, 15)`; `(3, Accessories, Water Bottle, 12.99, 10)`; `(4, Books, Sketchbook, 15.00, 8)` |
| `bankdata` | `(1, ava_bank, bankpass1, 250.00, 421105, ava_demo@bank)`; `(2, ben_bank, bankpass2, 180.50, 531206, ben_demo@bank)`; `(3, chen_bank, bankpass3, 95.00, 641307, chen_demo@bank)`; `(4, pistore_online, storepass, 0.00, 751408, pistore_online@bank)` |
| `shoppingcart` | `(1, 1, 2)`; `(1, 3, 1)`; `(2, 2, 1)`; `(3, 4, 1)` where columns are `(user_id, product_id, quantity)` |
| `transactiondata` | `(1, ava_bank, pistore_online, U, 9.00, 1)`; `(2, ben_bank, pistore_online, N, 8.25, 1)`; `(3, chen_bank, pistore_online, U, 500.00, 0)` where columns are `(user_id, sender_username, receiver_username, payment_method, payment_amount, payment_status)` |

### Executable setup and seed SQL

Run these statements only in a fresh local demonstration database. They preserve the supplied column types and constraints and omit the instance-specific AUTO_INCREMENT counters. Creation order places referenced tables first.

```sql
CREATE DATABASE IF NOT EXISTS e_commerce
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE e_commerce;

CREATE TABLE `userdata` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(100) DEFAULT NULL,
  `password` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `inventory` (
  `product_id` int NOT NULL AUTO_INCREMENT,
  `product_category` varchar(100) NOT NULL,
  `product_name` varchar(100) NOT NULL,
  `product_price` decimal(5,2) NOT NULL,
  `product_quantity` int NOT NULL,
  PRIMARY KEY (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `bankdata` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(100) NOT NULL,
  `password` varchar(50) NOT NULL,
  `account_balance` decimal(10,2) NOT NULL,
  `upi_pin` int NOT NULL,
  `upi_id` varchar(50) NOT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `card_number` (`upi_pin`),
  UNIQUE KEY `upi_id` (`upi_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `shoppingcart` (
  `user_id` int NOT NULL,
  `product_id` int NOT NULL,
  `quantity` int NOT NULL DEFAULT '1',
  PRIMARY KEY (`user_id`,`product_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `shoppingcart_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `userdata` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `shoppingcart_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `inventory` (`product_id`) ON DELETE CASCADE,
  CONSTRAINT `shoppingcart_chk_1` CHECK ((`quantity` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `transactiondata` (
  `transaction_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `sender_username` varchar(50) NOT NULL,
  `receiver_username` varchar(50) NOT NULL,
  `payment_method` varchar(30) NOT NULL,
  `payment_amount` decimal(10,2) NOT NULL,
  `payment_status` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`transaction_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `transactiondata_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `bankdata` (`user_id`),
  CONSTRAINT `transactiondata_chk_1` CHECK ((`payment_amount` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

INSERT INTO `userdata` (`user_id`, `username`, `password`) VALUES
  (1, 'demo_ava', 'cartpass1'),
  (2, 'demo_ben', 'cartpass2'),
  (3, 'demo_chen', 'cartpass3');

INSERT INTO `inventory` (`product_id`, `product_category`, `product_name`, `product_price`, `product_quantity`) VALUES
  (1, 'Books', 'Notebook', 4.50, 20),
  (2, 'Stationery', 'Pen Set', 8.25, 15),
  (3, 'Accessories', 'Water Bottle', 12.99, 10),
  (4, 'Books', 'Sketchbook', 15.00, 8);

INSERT INTO `bankdata` (`user_id`, `username`, `password`, `account_balance`, `upi_pin`, `upi_id`) VALUES
  (1, 'ava_bank', 'bankpass1', 250.00, 421105, 'ava_demo@bank'),
  (2, 'ben_bank', 'bankpass2', 180.50, 531206, 'ben_demo@bank'),
  (3, 'chen_bank', 'bankpass3', 95.00, 641307, 'chen_demo@bank'),
  (4, 'pistore_online', 'storepass', 0.00, 751408, 'pistore_online@bank');

INSERT INTO `shoppingcart` (`user_id`, `product_id`, `quantity`) VALUES
  (1, 1, 2), (1, 3, 1), (2, 2, 1), (3, 4, 1);

INSERT INTO `transactiondata` (`user_id`, `sender_username`, `receiver_username`, `payment_method`, `payment_amount`, `payment_status`) VALUES
  (1, 'ava_bank', 'pistore_online', 'U', 9.00, 1),
  (2, 'ben_bank', 'pistore_online', 'N', 8.25, 1),
  (3, 'chen_bank', 'pistore_online', 'U', 500.00, 0);
```

## Installation and Setup

### Prerequisites

- Python 3.14, as stated in the project context.
- MySQL 8.0 server.
- A local MySQL account with permission to create the database and tables.
- `mysql-connector-python`.
- MySQL 8.0 is recommended so that the supplied collation and CHECK constraints are supported as documented.

### Steps

1. Clone the repository:

   ```powershell
   git clone <repository-url>
   cd <repository-directory>
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the connector:

   ```powershell
   python -m pip install mysql-connector-python
   ```

4. Run the database creation and table statements in the “Executable setup and seed SQL” section below. They create `userdata`, `inventory`, and `bankdata` before dependent tables, preserve the verified constraints, and omit instance-specific AUTO_INCREMENT counters while retaining auto-incrementing columns.

5. Configure the connection in `src/backend/sql_connection.py`. The current code hard-codes `localhost`, user `root`, a password placeholder, and database `e_commerce`; it does not prompt for connection details or read environment variables. Replace the placeholder locally with a suitable database credential before running. Do not commit credentials.

6. The same SQL block inserts fictional demonstration records, including the store receiver accounts expected by the payment UI.

7. From the `src` directory, run:

   ```powershell
   python main.py
   ```

The schema and demonstration records are documented here. A repository clone URL is still needed in place of `<repository-url>`, and the local MySQL password must be configured in the connection module.

## Application Usage

1. Start `main.py` from `src` and choose login, registration, or exit.
2. Register an e-commerce username and password, then log in. Registration returns to the menu; it does not automatically sign in.
3. Use the shopping menu to browse categories, add a product by its displayed index, view the cart, or proceed to checkout.
4. At checkout, select net banking or UPI and enter credentials for an existing simulated bank account. The receiver must match the store account configured in `payments_ui.py`.
5. A successful payment updates balances, records the transaction, and clears the signed-in user’s persistent cart.
6. Choose exit from the shopping menu to leave.

The remove option displays the signed-in user’s persisted cart, then deletes the selected product row or subtracts the requested quantity. Selecting “A” removes the full row. The database CHECK constraint requires remaining quantities to stay positive; removing the full quantity deletes the row instead.

## Project Scope and Limitations

- The interface is a terminal CLI; there is no GUI or web interface.
- Payments are simulated by changing database balances. No real bank or payment gateway is contacted.
- Bank accounts must already exist in `bankdata`; account registration is outside the project scope.
- E-commerce users and bank accounts are separate identities and are not linked by a foreign key.
- User passwords, bank passwords, and UPI PINs are checked as stored values rather than using password hashing. The project is not production-ready or security-audited.
- Database credentials are hard-coded in the connection module and must be configured in source for a local setup.
- Product stock is checked when adding to the cart, but payment code does not decrement inventory stock.
- No standalone schema or seed file is included; the required SQL is provided in this README.

These boundaries keep the project focused on backend e-commerce operations without implementing an entire banking system.

## Future Scope

Possible extensions, not currently implemented, include a graphical or web interface, REST API, hashed credentials and safer secret configuration, order management, administrative inventory tools, stock updates during completed checkout, and integration with a payment sandbox.

## Contributors

PyCart was developed as a group project.

- Contributor names: [Add group member names]

## Verification Notes

The documentation was prepared from the project source files and the supplied `SHOW CREATE TABLE` definitions. No database connection was made. The repository contains no declared GitHub URL, so the clone command uses a placeholder. Local database credentials must be set in the connection module before execution. Cart removal has not been exercised against a MySQL instance in this change.
