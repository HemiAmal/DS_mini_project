from data_structures import Stack, Queue, insertion_sort, binary_search
from datetime import datetime

# The one who are doing the Donating System make the changes as per you code here. 
# Njn just rough aayi onnu nddakinne ollu. Just to make the interface of each options same.
# you can change the functions and all. 
class DonorHelper:
    def __init__(self, db, auth_system):
        self.db = db
        self.auth_system = auth_system
        self.undo_stack = Stack()
        self.delivery_queue = Queue()  # Using Queue for managing delivery orders <-------------- DS 
    
    def create_donation(self, item_type, quantity, description=None):
        user_id = self.auth_system.get_current_user()['id']
        
        try:
            self.db.cursor.execute(
                "INSERT INTO donations (donor_id, item_type, quantity, description) VALUES (?, ?, ?, ?)",
                (user_id, item_type, quantity, description)
            )
            donation_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            
            self.undo_stack.push({
                'action': 'create_donation',
                'donation_id': donation_id
            })
            
            return True, f"Donation created successfully with ID: {donation_id}."
        except Exception as e:
            return False, f"Error creating donation: {str(e)}"
    
    def register_as_transporter(self, vehicle_type, capacity, location):
        user_id = self.auth_system.get_current_user()['id']
        
        self.db.cursor.execute(
            "SELECT * FROM transporters WHERE user_id = ?",
            (user_id,)
        )
        existing = self.db.cursor.fetchone()
        
        if existing:
            return False, "You are already registered as a transporter."
        
        try:
            self.db.cursor.execute(
                "INSERT INTO transporters (user_id, vehicle_type, capacity, location) VALUES (?, ?, ?, ?)",
                (user_id, vehicle_type, capacity, location)
            )
            transporter_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            
            self.undo_stack.push({
                'action': 'register_as_transporter',
                'transporter_id': transporter_id
            })
            
            return True, f"Successfully registered as a transporter with ID: {transporter_id}."
        except Exception as e:
            return False, f"Error registering as transporter: {str(e)}"
    
    def view_my_donations(self):
        user_id = self.auth_system.get_current_user()['id']
        self.db.cursor.execute(
            "SELECT * FROM donations WHERE donor_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        donations = self.db.cursor.fetchall()
        
        if not donations:
            return False, "No donations found for your account."
        
        # Sort donations by quantity using insertion sort
        sorted_donations = insertion_sort(list(donations))
        
        result = "Your Donations:\n"
        result += "+----+-------------------+-----------------+-------------------+-----------------------+-----------------------------+\n"
        result += "| ID |    Item Type      |    Quantity     |       Status      |      Description      |          Created            |\n"
        result += "+----+-------------------+-----------------+-------------------+-----------------------+-----------------------------+\n"
        
        for donation in sorted_donations:
            description = donation[4] if donation[4] else "N/A"
            result += f"| {donation[0]:<2} | {donation[2]:<10} | {donation[3]:<8} | {donation[5]:<12} | {description:<14} | {donation[6]:<19} |\n"
        
        result += "+----+-------------------+-----------------+-------------------+-----------------------+-----------------------------+\n"
        return True, result
    
    def view_my_transporter_profile(self):
        user_id = self.auth_system.get_current_user()['id']
        self.db.cursor.execute(
            "SELECT * FROM transporters WHERE user_id = ?",
            (user_id,)
        )
        transporter = self.db.cursor.fetchone()
        
        if not transporter:
            return False, "You are not registered as a transporter."
        
        result = "Transporter Profile:\n"
        result += "+----+---------------------+-----------------+-----------------------+-------------------+\n"
        result += "| ID |     Vehicle Type    |     Capacity    |         Location      |      Available    |\n"
        result += "+----+---------------------+-----------------+-----------------------+-------------------+\n"
        result += f"| {transporter[0]:<2} | {transporter[2]:<12} | {transporter[3]:<8} | {transporter[4]:<14} | {'Yes' if transporter[5] else 'No':<10} |\n"
        result += "+----+---------------------+-----------------+-----------------------+-------------------+\n"
        
        return True, result
    
    def update_transporter_availability(self, available):
        user_id = self.auth_system.get_current_user()['id']
        
        self.db.cursor.execute(
            "SELECT * FROM transporters WHERE user_id = ?",
            (user_id,)
        )
        transporter = self.db.cursor.fetchone()
        
        if not transporter:
            return False, "You are not registered as a transporter."
        
        try:
            self.db.cursor.execute(
                "UPDATE transporters SET available = ? WHERE user_id = ?",
                (1 if available else 0, user_id)
            )
            self.db.conn.commit()
            
            status = "available" if available else "unavailable"
            return True, f"Transporter status updated to {status}."
        except Exception as e:
            return False, f"Error updating transporter availability: {str(e)}"
    
    def view_delivery_orders(self):
        user_id = self.auth_system.get_current_user()['id']
        
        self.db.cursor.execute(
            "SELECT id FROM transporters WHERE user_id = ?",
            (user_id,)
        )
        transporter = self.db.cursor.fetchone()
        
        if not transporter:
            return False, "You are not registered as a transporter."
        
        transporter_id = transporter[0]
        
        self.db.cursor.execute(
            """SELECT a.id, r.item_type, r.quantity, rc.name as requester_name, rc.location as requester_location,
                      d.item_type as donation_item, d.quantity as donation_quantity, u.name as donor_name,
                      a.status, a.created_at
               FROM allocations a
               JOIN relief_requests r ON a.request_id = r.id
               JOIN relief_centers rc ON r.requester_id = rc.user_id
               JOIN donations d ON a.donation_id = d.id
               JOIN users u ON d.donor_id = u.id
               WHERE a.transporter_id = ?
               ORDER BY a.created_at DESC""",
            (transporter_id,)
        )
        orders = self.db.cursor.fetchall()
        
        if not orders:
            return False, "No delivery orders found."
        
        # Add orders to the delivery queue
        for order in orders:
            self.delivery_queue.enqueue(order)
        
        result = "Your Delivery Orders:\n"
        result += "+----+-------------------+-----------------+-----------------------+-----------------------+-------------------+-----------------------------+\n"
        result += "| ID |      Request      |     Quantity    |         From          |            To         | Status            | Created                     |\n"
        result += "+----+-------------------+-----------------+-----------------------+-----------------------+-------------------+-----------------------------+\n"
        
        for order in orders:
            result += f"| {order[0]:<2} | {order[1]:<10} | {order[2]:<8} | {order[6]:<14} ({order[7]:<10}) | {order[3]:<14} | {order[8]:<10} | {order[9]:<19} |\n"
        
        result += "+----+-------------------+-----------------+-----------------------+-----------------------+-------------------+-----------------------------+\n"
        return True, result
    
    def process_next_delivery(self):
        if self.delivery_queue.is_empty():
            return False, "No delivery orders in queue."
        
        next_order = self.delivery_queue.dequeue()
        return True, f"Processing next delivery: {next_order[1]} ({next_order[2]}) from {next_order[6]} to {next_order[3]}"
    
    def search_donation(self, donation_id):
        user_id = self.auth_system.get_current_user()['id']
        self.db.cursor.execute(
            "SELECT * FROM donations WHERE donor_id = ?",
            (user_id,)
        )
        donations = self.db.cursor.fetchall()
        
        donation_ids = [d[0] for d in donations]
        donation_ids.sort()
        
        # Use binary search to find the donation <-------------------------    DS used here.
        index = binary_search(donation_ids, donation_id)
        
        if index != -1:
            donation = donations[index]
            result = f"Donation Found:\n"
            result += f"ID: {donation[0]}\n"
            result += f"Item Type: {donation[2]}\n"
            result += f"Quantity: {donation[3]}\n"
            result += f"Status: {donation[5]}\n"
            result += f"Description: {donation[4] if donation[4] else 'N/A'}\n"
            result += f"Created: {donation[6]}\n"
            return True, result
        
        return False, f"Donation with ID {donation_id} not found."
    
    def update_delivery_status(self, allocation_id, status):
        user_id = self.auth_system.get_current_user()['id']
        
        self.db.cursor.execute(
            "SELECT id FROM transporters WHERE user_id = ?",
            (user_id,)
        )
        transporter = self.db.cursor.fetchone()
        
        if not transporter:
            return False, "You are not registered as a transporter."
        
        transporter_id = transporter[0]
        
        self.db.cursor.execute(
            "SELECT * FROM allocations WHERE id = ? AND transporter_id = ?",
            (allocation_id, transporter_id)
        )
        allocation = self.db.cursor.fetchone()
        
        if not allocation:
            return False, "Invalid allocation ID or the allocation does not belong to you."
        
        valid_statuses = ['pending', 'in_transit', 'delivered']
        if status not in valid_statuses:
            return False, f"Invalid status. Valid statuses are: {', '.join(valid_statuses)}"
        
        try:
            self.db.cursor.execute(
                "UPDATE allocations SET status = ? WHERE id = ?",
                (status, allocation_id)
            )
            
            if status == 'delivered':
                self.db.cursor.execute(
                    "UPDATE allocations SET delivery_date = ? WHERE id = ?",
                    (datetime.now(), allocation_id)
                )
                
                donation_id = allocation[2]
                self.db.cursor.execute(
                    "UPDATE donations SET status = 'delivered' WHERE id = ?",
                    (donation_id,)
                )
                
                request_id = allocation[1]
                self.db.cursor.execute(
                    "UPDATE relief_requests SET status = 'fulfilled' WHERE id = ?",
                    (request_id,)
                )
                
                self.db.cursor.execute(
                    "UPDATE transporters SET available = 1 WHERE id = ?",
                    (transporter_id,)
                )
                
                self.db.cursor.execute(
                    "INSERT INTO transactions (allocation_id, amount, status) VALUES (?, ?, 'pending')",
                    (allocation_id, 100.0)
                )
            
            self.db.conn.commit()
            return True, f"Delivery status updated to '{status}' successfully."
        except Exception as e:
            return False, f"Error updating delivery status: {str(e)}"
    
    def undo_last_action(self):
        if self.undo_stack.is_empty():
            return False, "No actions to undo."
        
        last_action = self.undo_stack.pop()
        
        if last_action['action'] == 'create_donation':
            try:
                self.db.cursor.execute(
                    "DELETE FROM donations WHERE id = ?",
                    (last_action['donation_id'],)
                )
                self.db.conn.commit()
                return True, "Successfully undone: Donation creation."
            except Exception as e:
                return False, f"Error undoing donation creation: {str(e)}"
        
        elif last_action['action'] == 'register_as_transporter':
            try:
                self.db.cursor.execute(
                    "DELETE FROM transporters WHERE id = ?",
                    (last_action['transporter_id'],)
                )
                self.db.conn.commit()
                return True, "Successfully undone: Transporter registration."
            except Exception as e:
                return False, f"Error undoing transporter registration: {str(e)}"
        
        return False, "Unknown action to undo."