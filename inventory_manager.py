import sqlite3
from datetime import datetime

DB_NAME = "shop_inventory.db"

def connect_db():
    """Establishes connection to DB and enables Foreign Key constraints."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")  # Enforces data integrity
    return conn

def init_db():
    """Creates tables if they do not exist."""
    with connect_db() as conn:
        cursor = conn.cursor()
        
        # 1. Categories Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        ''')
        
        # 2. Products Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                price REAL NOT NULL CHECK(price >= 0),
                quantity INTEGER NOT NULL CHECK(quantity >= 0),
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
            )
        ''')
        
        # 3. Sales Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                sale_date TEXT NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
        ''')
        conn.commit()
    print("Database initialized successfully.")

# --- DATA OPERATIONS ---

def add_category(name):
    """Inserts a new product category."""
    try:
        with connect_db() as conn:
            conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
            print(f"Category '{name}' successfully added.")
    except sqlite3.IntegrityError:
        print(f"Error: Category '{name}' already exists.")

def add_product(name, category_name, price, quantity):
    """Inserts a product by looking up the specified category ID."""
    with connect_db() as conn:
        cursor = conn.cursor()
        
        # Find category ID by its name
        cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
        category = cursor.fetchone()
        
        if not category:
            print(f"Error: Category '{category_name}' not found. Create it first.")
            return
            
        category_id = category[0]
        
        cursor.execute('''
            INSERT INTO products (name, category_id, price, quantity)
            VALUES (?, ?, ?, ?)
        ''', (name, category_id, price, quantity))
        print(f"Product '{name}' successfully added to stock.")

def make_sale(product_id, quantity_to_sell):
    """Processes a sale: verifies stock, deducts quantity, and logs the sale in a transaction."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # Check stock availability
        cursor.execute("SELECT name, quantity FROM products WHERE id = ?", (product_id,))
        product = cursor.fetchone()
        
        if not product:
            print("Error: Product ID not found.")
            return
            
        p_name, current_quantity = product
        
        if current_quantity < quantity_to_sell:
            print(f"Error: Insufficient stock for '{p_name}'. Available: {current_quantity}.")
            return
            
        # Transaction Block: Update stock and insert sales log
        cursor.execute("UPDATE products SET quantity = quantity - ? WHERE id = ?", (quantity_to_sell, product_id))
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO sales (product_id, quantity, sale_date) VALUES (?, ?, ?)", 
                       (product_id, quantity_to_sell, now))
        
        conn.commit()
        print(f"Successfully sold {quantity_to_sell} units of '{p_name}'.")
        
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Transaction failed: {e}")
    finally:
        conn.close()

# --- DATA RETRIEVAL (For Web UI) ---

def get_all_products():
    """Returns a list of all products with their category names."""
    with connect_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.id, p.name, c.name, p.price, p.quantity 
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
        ''')
        return cursor.fetchall()

def get_all_categories():
    """Returns a list of all available categories."""
    with connect_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM categories")
        return cursor.fetchall()