from data_structures import Stack, BinarySearchTree, bubble_sort, linear_search
from datetime import datetime

class ReliefRequester:
    def __init__(self, db, auth_system):
        self.db = db
        self.auth_system = auth_system
        self.undo_stack = Stack()   # <------------ DS
        self.requests_tree = BinarySearchTree()  # <------------ DS
    
    def create_relief_center(self, name, location, capacity=None, current_population=None):
        user_id = self.auth_system.get_current_user()['id']
        
        try:
            self.db.cursor.execute(
                "INSERT INTO relief_centers (user_id, name, location, capacity, current_population) VALUES (?, ?, ?, ?, ?)",
                (user_id, name, location, capacity, current_population)
            )
            center_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            
            self.undo_stack.push({
                'action': 'create_relief_center',
                'center_id': center_id
            })
            
            return True, f"Relief center '{name}' created successfully with ID: {center_id}."
        except Exception as e:
            return False, f"Error creating relief center: {str(e)}"
    
    def create_request(self, item_type, quantity, urgency, description=None):
        user_id = self.auth_system.get_current_user()['id']
        
        if urgency < 1 or urgency > 5:
            return False, "Urgency must be between 1 (lowest) and 5 (highest)."
        
        try:
            self.db.cursor.execute(
                "INSERT INTO relief_requests (requester_id, item_type, quantity, urgency, description) VALUES (?, ?, ?, ?, ?)",
                (user_id, item_type, quantity, urgency, description)
            )
            request_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            
            self.requests_tree.insert(request_id)
            
            self.undo_stack.push({
                'action': 'create_request',
                'request_id': request_id
            })
            
            return True, f"Relief request created successfully with ID: {request_id}."
        except Exception as e:
            return False, f"Error creating relief request: {str(e)}"
    
    def view_my_centers(self):
        user_id = self.auth_system.get_current_user()['id']
        self.db.cursor.execute(
            "SELECT * FROM relief_centers WHERE user_id = ?",
            (user_id,)
        )
        centers = self.db.cursor.fetchall()
        
        if not centers:
            return False, "No relief centers found for your account."
        
        # Sort centers by name using bubble sort <-----------------DS used
        sorted_centers = bubble_sort(list(centers))
        
        result = "Your Relief Centers:\n"
        result += "+----+----------------------+----------------+----------------+----------------+\n"
        result += "| ID | Name                 | Location       | Capacity       | Population     |\n"
        result += "+----+----------------------+----------------+----------------+----------------+\n"
        
        for center in sorted_centers:
            capacity = str(center[4]) if center[4] else "N/A"
            population = str(center[5]) if center[5] else "N/A"
            result += f"| {center[0]:<2} | {center[2]:<20} | {center[3]:<14} | {capacity:<14} | {population:<14} |\n"
        
        result += "+----+----------------------+----------------+----------------+----------------+\n"
        return True, result
    
    def view_my_requests(self):
        user_id = self.auth_system.get_current_user()['id']
        self.db.cursor.execute(
            "SELECT * FROM relief_requests WHERE requester_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        requests = self.db.cursor.fetchall()
        
        if not requests:
            return False, "No relief requests found for your account."
        
        result = "Your Relief Requests:\n"
        result += "+----+------------+----------+---------+------------+----------------+----------------------+\n"
        result += "| ID | Item Type  | Quantity | Urgency | Status     | Description    | Created              |\n"
        result += "+----+------------+----------+---------+------------+----------------+----------------------+\n"
        
        for request in requests:
            description = request[5] if request[5] else "N/A"
            result += f"| {request[0]:<2} | {request[2]:<10} | {request[3]:<8} | {request[4]:<7} | {request[6]:<12} | {description:<14} | {request[7]:<19} |\n"
        
        result += "+----+------------+----------+---------+------------+----------------+----------------------+\n"
        return True, result
    
    def search_request(self, request_id):
        # Using BST for efficient searching           <----------------- DS use
        found_node = self.requests_tree.search(request_id)
        
        if found_node:
            self.db.cursor.execute(
                "SELECT * FROM relief_requests WHERE id = ?",
                (request_id,)
            )
            request = self.db.cursor.fetchone()
            
            if request:
                result = f"Request Found:\n"
                result += f"ID: {request[0]}\n"
                result += f"Item Type: {request[2]}\n"
                result += f"Quantity: {request[3]}\n"
                result += f"Urgency: {request[4]}\n"
                result += f"Status: {request[6]}\n"
                result += f"Description: {request[5] if request[5] else 'N/A'}\n"
                result += f"Created: {request[7]}\n"
                return True, result
        
        return False, f"Request with ID {request_id} not found."
    
    def undo_last_action(self):
        if self.undo_stack.is_empty():
            return False, "No actions to undo."
        
        last_action = self.undo_stack.pop()
        
        if last_action['action'] == 'create_relief_center':
            try:
                self.db.cursor.execute(
                    "DELETE FROM relief_centers WHERE id = ?",
                    (last_action['center_id'],)
                )
                self.db.conn.commit()
                return True, "Successfully undone: Relief center creation."
            except Exception as e:
                return False, f"Error undoing relief center creation: {str(e)}"
        
        elif last_action['action'] == 'create_request':
            try:
                self.db.cursor.execute(
                    "DELETE FROM relief_requests WHERE id = ?",
                    (last_action['request_id'],)
                )
                self.db.conn.commit()
                
                # Remove from BST
                self.requests_tree.search(last_action['request_id'])
                
                return True, "Successfully undone: Relief request creation."
            except Exception as e:
                return False, f"Error undoing relief request creation: {str(e)}"
        
        return False, "Unknown action to undo."