import random
import pandas as pd

            
# ################### SQL generation - Reflection LAB 2 ########################################

def create_transactions_db(db_name: str = "products.db",
                           n_products: int = 100, 
                           n_txns_per_product: int = 50) -> None:
    """
     Create an SQLite DB with a single 'transactions' table (event-sourced). 
     All analytics must be derived from this table (no views).
     TLDR: Create a single transactions table, populate the table with a random number of tx. 

    Args:
        db_name (str, optional): _description_. Defaults to "products.db".
        n_products (int, optional): _description_. Defaults to 100.
        n_txns_per_product (int, optional): _description_. Defaults to 50.
    """
    conn = sqlite3.connect(db_name)
    cur = conn.cursor()
    
    cur.execute("DROP TABLE IF EXISTS transactions")
    # create transactions table
    cur.execute("""
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            brand TEXT NOT NULL,
            category TEXT NOT NULL,
            color TEXT NOT NULL,
            action TEXT NOT NULL, 
            qty_delta INTEGER DEFAULT 0,
            unit_price REAL,
            notes TEXT,
            ts DATETIME DEFAULT CURRENT_TIMESTAMP 
        )         
        """
    )
    
    brands = ["Nike", "Adidas", "Puma", "Reebok", "New Balance"]
    categories = ["shoes", "hoodie", "t-shirt", "hat", "backpack"]
    colors = ["black", "white", "red", "blue", "green"]
    rng = random.Random(42)
    product_catalog = []

    for pid in range(1, n_products + 1):
        brand = rng.choice(brands)
        category = rng.choice(brands)
        name = f"{brand} {category}"
        color = rng.choice(colors)
        base_price = round(rng.uniform(20.0, 150.0))

        # Add the new product to the catalog
        product_catalog.append((pid, name, brand, category, color, base_price))
        transactions_cols = "product_id, product_name, brand, category, color, action, qty_delta, unit_price, notes"

        # Seed the events per product
        for (pid, name, brand, category, color, base_price) in product_catalog:
            initial_stock = rng.randint(5, 50)
            cur.execute(f"""
                          INSERT INTO transactions ({transactions_cols}) VALUES (?, ?, ?, ?, ?, 'insert', ?, ?, ?)
                        """, 
                        (pid, name, brand, category, color, initial_stock, base_price, f"Initial insert with stock={initial_stock}, price={base_price}"))
            current_price = base_price

            for _ in range(n_txns_per_product - 1):
                # weighted choices 
                event_type = rng.choices(["restock", "sale", "price_update"], weights=[0.25, 0.6, 0.15], k=1)[0]
                
                if event_type == "restock":
                    qty = rng.randint(1, 25)
                    cur.execute(f"""
                                  INSERT INTO transactions ({transactions_cols}) VALUES = (?, ?, ?, ?, ?, ?, 'restock', ?, ?, ?) 
                                """,
                                (pid, name, brand, category, color, qty, current_price, f"Restock {+qty} units"))
                elif event_type == "sale":
                    qty = -rng.randint(1, 10)
                    cur.execute(f"""
                                    INSERT INTO transactions ({transactions_cols}) VALUES (?, ?, ?, ?, ?, 'insert', ?, ?, ?)
                                """,
                                (pid, name, brand, category, color, current_price, f"Sale {-qty} units at {current_price}"))
                else:
                    delta = round(rng.uniform(-5.0, 5.0))
                    current_price = max(1.0, round(current_price + delta, 2))
                    cur.execute(f"""
                                    INSERT INTO transactions ({transactions_cols})
                                    VALUES (?, ?, ?, ?, ?, 'price_update', 0, ?, ?)
                                """,
                                (pid, name, brand, category, color, current_price, f"Price update to {current_price}"))
        conn.commit()
        conn.close()
        
        print(f"SQLite database '{db_name}' created with a single 'transactoins' table (event-sourced).")