from datetime import datetime
import hashlib
from data_structures import LinkedList, HashTable

# Guys please  don't make any  changes in this page.

class AuthSystem:
    def __init__(self, db):
        self.db = db
        self.current_user = None
        self.user_sessions = LinkedList()  # Using LinkedList to track active sessions    <---------- DS 
        self.user_cache = HashTable(20)   # <––––––– DS
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register(self, username, password, role, name, contact_info=None):
        hashed_password = self.hash_password(password)
        try:
            self.db.cursor.execute(
                "INSERT INTO users (username, password, role, name, contact_info) VALUES (?, ?, ?, ?, ?)",
                (username, hashed_password, role, name, contact_info)
            )
            self.db.conn.commit()
            
            user_id = self.db.cursor.lastrowid
            self.user_cache.insert(username, {
                'id': user_id,
                'username': username,
                'role': role,
                'name': name,
                'contact_info': contact_info,
                'verified': 0
            })
            
            return True, "Registration successful. Please wait for admin verification."
        except Exception as e:
            return False, f"Registration failed: {str(e)}"
    
    def login(self, username, password):
        cached_user = self.user_cache.get(username)
        if cached_user:
            user_data = cached_user
        else:
            self.db.cursor.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            )
            user = self.db.cursor.fetchone()
            
            if not user:
                return False, "Invalid username or password."
            
            user_data = {
                'id': user[0],
                'username': user[1],
                'role': user[3],
                'name': user[4],
                'contact_info': user[5],
                'verified': user[6]
            }
            
            self.user_cache.insert(username, user_data)
        
        # Verify password         <----------- Here I used the hashing technique
        hashed_password = self.hash_password(password)
        self.db.cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, hashed_password)
        )
        user = self.db.cursor.fetchone()
        
        if user:
            if user_data['role'] != 'admin' and user_data['verified'] == 0:
                return False, "Account not verified by admin yet."
            
            self.current_user = user_data
            
            self.user_sessions.append({
                'user_id': user_data['id'],
                'username': username,
                'login_time': datetime.now()
            })
            
            return True, "Login successful."
        return False, "Invalid username or password."
    
    def logout(self):
        if self.current_user:
            current = self.user_sessions.head
            prev = None
            while current:
                if current.data['user_id'] == self.current_user['id']:
                    if prev:
                        prev.next = current.next
                    else:
                        self.user_sessions.head = current.next
                    break
                prev = current
                current = current.next
            
            self.current_user = None
            return True, "Logged out successfully."
        return False, "No user is currently logged in."
    
    def is_logged_in(self):
        return self.current_user is not None
    
    def get_current_user(self):
        return self.current_user
    
    def get_active_sessions(self):
        sessions = []
        current = self.user_sessions.head
        while current:
            sessions.append(current.data)
            current = current.next
        return sessions