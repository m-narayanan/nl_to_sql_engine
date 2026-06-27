import database

def drop_tables(conn):
    conn.execute("DROP TABLE IF EXISTS orders;")
    conn.execute("DROP TABLE IF EXISTS customers;")
    conn.execute("DROP TABLE IF EXISTS products;")

def create_tables(conn):
    drop_tables(conn)
    conn.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_qty INTEGER NOT NULL
        );
    """)
    conn.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT NOT NULL,
            ordered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    """)

def seed_customers(conn):
    names = ["Alice", "Bob", "Charlie", "David", "Emma", "Frank", "Grace", "Henry", "Ivy", "Jack", "Karl", "Lily", "Mila", "Noah", "Olivia", "Peter", "Quinn", "Ryan", "Sophia", "Thomas"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"]
    for i in range(1, 60):
        name = names[i % len(names)] + f" {i}"
        email = f"user{i}@example.com"
        city = cities[i % len(cities)]
        conn.execute("INSERT INTO customers (name, email, city) VALUES (?, ?, ?);", (name, email, city))

def seed_products(conn):
    categories = ["Electronics", "Clothing", "Home & Kitchen", "Books", "Sports"]
    item_names = {
        "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Camera", "Tablet", "Speaker", "Charger", "Keyboard", "Mouse", "Monitor"],
        "Clothing": ["T-Shirt", "Jeans", "Jacket", "Sweater", "Socks", "Sneakers", "Cap", "Gloves", "Scarf", "Belt", "Dress"],
        "Home & Kitchen": ["Coffee Maker", "Blender", "Toaster", "Air Fryer", "Knife Set", "Pan", "Plate", "Mug", "Vacuum", "Lamp", "Clock"],
        "Books": ["Fiction Novel", "Sci-Fi Book", "History Biography", "Mystery Thriller", "Poetry Anthology", "Comic Book", "Cookbook", "Textbook", "Self-Help Book", "Art Guide", "Travel Journal"],
        "Sports": ["Football", "Basketball", "Tennis Racket", "Yoga Mat", "Dumbbell", "Water Bottle", "Running Shoes", "Bicycle", "Gym Bag", "Goggles", "Jump Rope"]
    }
    idx = 1
    for cat in categories:
        for item in item_names[cat]:
            price = round(10.0 + (idx * 3.5) % 150.0, 2)
            stock = 10 + (idx * 7) % 90
            conn.execute("INSERT INTO products (name, category, price, stock_qty) VALUES (?, ?, ?, ?);", (item, cat, price, stock))
            idx += 1

def seed_orders(conn):
    statuses = ["Completed", "Pending", "Shipped", "Cancelled"]
    for idx in range(1, 65):
        cust_id = 1 + (idx * 3) % 59
        prod_id = 1 + (idx * 5) % 55
        qty = 1 + (idx * 2) % 5
        cursor = conn.execute("SELECT price FROM products WHERE id = ?;", (prod_id,))
        price = cursor.fetchone()[0]
        total = round(price * qty, 2)
        status = statuses[idx % len(statuses)]
        date = f"2026-06-{(idx % 27) + 1:02d} 14:30:00"
        conn.execute("INSERT INTO orders (customer_id, product_id, quantity, total_price, status, ordered_at) VALUES (?, ?, ?, ?, ?, ?);", (cust_id, prod_id, qty, total, status, date))

def main():
    with database.get_db_connection() as conn:
        create_tables(conn)
        seed_customers(conn)
        seed_products(conn)
        seed_orders(conn)
        conn.commit()
    print("Database initialized and seeded successfully with 50+ rows per table.")

if __name__ == "__main__":
    main()
