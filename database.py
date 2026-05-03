import sqlite3
import os

def init_db():
    db_path = "restaurant.db"
    
    # Check if database already exists
    if os.path.exists(db_path):
        os.remove(db_path)
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''
        CREATE TABLE tables (
            id INTEGER PRIMARY KEY,
            table_number INTEGER UNIQUE NOT NULL,
            capacity INTEGER NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('available', 'occupied', 'reserved'))
        )
    ''')

    cursor.execute('''
        CREATE TABLE menu (
            id INTEGER PRIMARY KEY,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE reservations (
            id INTEGER PRIMARY KEY,
            customer_name TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            table_id INTEGER,
            reservation_time DATETIME NOT NULL,
            number_of_guests INTEGER NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('pending', 'confirmed', 'cancelled')),
            FOREIGN KEY(table_id) REFERENCES tables(id)
        )
    ''')

    # Insert dummy data for tables
    tables_data = [
        (1, 2, 'available'),
        (2, 2, 'available'),
        (3, 4, 'available'),
        (4, 4, 'reserved'),
        (5, 6, 'available'),
        (6, 8, 'available')
    ]
    cursor.executemany("INSERT INTO tables (table_number, capacity, status) VALUES (?, ?, ?)", tables_data)

    # Insert dummy data for menu
    menu_data = [
        ('Nasi Goreng Spesial', 'Main Course', 35000, 'Nasi goreng dengan telur, ayam, dan udang'),
        ('Mie Goreng Seafood', 'Main Course', 40000, 'Mie goreng dengan udang dan cumi'),
        ('Ayam Bakar Madu', 'Main Course', 45000, 'Ayam bakar manis gurih dengan sambal'),
        ('Es Teh Manis', 'Beverage', 10000, 'Teh manis dingin segar'),
        ('Jus Jeruk', 'Beverage', 15000, 'Jus jeruk peras asli'),
        ('Pisang Goreng Keju', 'Dessert', 20000, 'Pisang goreng manis dengan taburan keju'),
        ('Pudding Coklat', 'Dessert', 25000, 'Pudding coklat lembut dengan vla')
    ]
    cursor.executemany("INSERT INTO menu (item_name, category, price, description) VALUES (?, ?, ?, ?)", menu_data)

    # Insert dummy data for reservations
    reservations_data = [
        ('Budi', '081234567890', 4, '2024-05-15 19:00:00', 4, 'confirmed'),
        ('Siti', '089876543210', None, '2024-05-16 20:00:00', 2, 'pending')
    ]
    cursor.executemany("INSERT INTO reservations (customer_name, contact_number, table_id, reservation_time, number_of_guests, status) VALUES (?, ?, ?, ?, ?, ?)", reservations_data)

    conn.commit()
    conn.close()
    print("Database initialized successfully at restaurant.db")

if __name__ == "__main__":
    init_db()
