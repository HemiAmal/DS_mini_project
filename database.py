import sqlite3
import json
from datetime import datetime


# Guys please don't make any changes in this page.

class Database:
    def __init__(self, db_name="disaster_relief.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            name TEXT NOT NULL,
            contact_info TEXT,
            verified INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS relief_centers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            capacity INTEGER,
            current_population INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS relief_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            requester_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            urgency INTEGER NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (requester_id) REFERENCES users(id)
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'available',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (donor_id) REFERENCES users(id)
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS transporters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            vehicle_type TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            location TEXT NOT NULL,
            available INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS allocations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id INTEGER NOT NULL,
            donation_id INTEGER NOT NULL,
            transporter_id INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            delivery_date TIMESTAMP,
            FOREIGN KEY (request_id) REFERENCES relief_requests(id),
            FOREIGN KEY (donation_id) REFERENCES donations(id),
            FOREIGN KEY (transporter_id) REFERENCES transporters(id)
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            latitude REAL,
            longitude REAL
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            origin_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            distance REAL NOT NULL,
            estimated_time REAL NOT NULL,
            FOREIGN KEY (origin_id) REFERENCES locations(id),
            FOREIGN KEY (destination_id) REFERENCES locations(id)
        )
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            allocation_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (allocation_id) REFERENCES allocations(id)
        )
        """)
        
        self.conn.commit()
    
    def backup_to_json(self, filename=None):
        if filename is None:
            filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        backup_data = {}
        
        tables = ['users', 'relief_centers', 'relief_requests', 'donations', 
                 'transporters', 'allocations', 'locations', 'routes', 'transactions']
        
        for table in tables:
            self.cursor.execute(f"SELECT * FROM {table}")
            columns = [column[0] for column in self.cursor.description]
            backup_data[table] = [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        
        with open(filename, 'w') as f:
            json.dump(backup_data, f, indent=4, default=str)
        
        return filename
    
    def restore_from_json(self, filename):
        with open(filename, 'r') as f:
            backup_data = json.load(f)
        
        tables = ['transactions', 'routes', 'locations', 'allocations', 
                 'transporters', 'donations', 'relief_requests', 'relief_centers', 'users']
        
        for table in tables:
            self.cursor.execute(f"DELETE FROM {table}")
        
        self.conn.commit()
        
        for table, data in backup_data.items():
            if data:
                columns = list(data[0].keys())
                placeholders = ', '.join(['?'] * len(columns))
                columns_str = ', '.join(columns)
                
                for row in data:
                    values = [row[column] for column in columns]
                    self.cursor.execute(f"INSERT INTO {table} ({columns_str}) VALUES ({placeholders})", values)
        
        self.conn.commit()
        return True
    
    def close(self):
        self.conn.close()