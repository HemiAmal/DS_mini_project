from data_structures import Stack, PriorityQueue, Graph, selection_sort
from datetime import datetime

class Admin:
    def __init__(self, db, auth_system):
        self.db = db
        self.auth_system = auth_system
        self.undo_stack = Stack()
        self.request_queue = PriorityQueue()  # Using PriorityQueue for urgent requests
    
    def verify_user(self, user_id):
        try:
            self.db.cursor.execute(
                "UPDATE users SET verified = 1 WHERE id = ?",
                (user_id,)
            )
            self.db.conn.commit()
            
            self.undo_stack.push({
                'action': 'verify_user',
                'user_id': user_id
            })
            
            return True, f"User with ID {user_id} has been verified successfully."
        except Exception as e:
            return False, f"Error verifying user: {str(e)}"
    
    def view_unverified_users(self):
        self.db.cursor.execute(
            "SELECT id, username, role, name, contact_info, created_at FROM users WHERE verified = 0"
        )
        users = self.db.cursor.fetchall()
        
        if not users:
            return False, "No unverified users found."
        
        result = "Unverified Users:\n"
        result += "+----+------------+------------+----------------+----------------+----------------------+\n"
        result += "| ID | Username   | Role       | Name           | Contact        | Created              |\n"
        result += "+----+------------+------------+----------------+----------------+----------------------+\n"
        
        for user in users:
            contact = user[4] if user[4] else "N/A"
            result += f"| {user[0]:<2} | {user[1]:<10} | {user[2]:<10} | {user[3]:<14} | {contact:<14} | {user[5]:<19} |\n"
        
        result += "+----+------------+------------+----------------+----------------+----------------------+\n"
        return True, result
    
    def view_all_users(self):
        self.db.cursor.execute(
            "SELECT id, username, role, name, contact_info, verified, created_at FROM users"
        )
        users = self.db.cursor.fetchall()
        
        if not users:
            return False, "No users found."
        
        # Sort users by creation date using selection sort
        sorted_users = selection_sort(list(users))
        
        result = "All Users:\n"
        result += "+----+------------+------------+----------------+----------------+----------+----------------------+\n"
        result += "| ID | Username   | Role       | Name           | Contact        | Verified | Created              |\n"
        result += "+----+------------+------------+----------------+----------------+----------+----------------------+\n"
        
        for user in sorted_users:
            contact = user[4] if user[4] else "N/A"
            verified = "Yes" if user[5] else "No"
            result += f"| {user[0]:<2} | {user[1]:<10} | {user[2]:<10} | {user[3]:<14} | {contact:<14} | {verified:<8} | {user[6]:<19} |\n"
        
        result += "+----+------------+------------+----------------+----------------+----------+----------------------+\n"
        return True, result
    
    def view_all_relief_centers(self):
        self.db.cursor.execute(
            """SELECT rc.id, rc.name, rc.location, rc.capacity, rc.current_population, u.name as manager_name
               FROM relief_centers rc
               JOIN users u ON rc.user_id = u.id"""
        )
        centers = self.db.cursor.fetchall()
        
        if not centers:
            return False, "No relief centers found."
        
        result = "All Relief Centers:\n"
        result += "+----+----------------------+----------------+----------------+----------------+----------------+\n"
        result += "| ID | Name                 | Location       | Capacity       | Population     | Manager        |\n"
        result += "+----+----------------------+----------------+----------------+----------------+----------------+\n"
        
        for center in centers:
            capacity = str(center[3]) if center[3] else "N/A"
            population = str(center[4]) if center[4] else "N/A"
            result += f"| {center[0]:<2} | {center[1]:<20} | {center[2]:<14} | {capacity:<14} | {population:<14} | {center[5]:<14} |\n"
        
        result += "+----+----------------------+----------------+----------------+----------------+----------------+\n"
        return True, result
    
    def view_all_requests(self):
        self.db.cursor.execute(
            """SELECT r.id, r.item_type, r.quantity, r.urgency, r.description, r.status, u.name as requester_name, rc.name as center_name, r.created_at
               FROM relief_requests r
               JOIN users u ON r.requester_id = u.id
               JOIN relief_centers rc ON r.requester_id = rc.user_id
               ORDER BY r.urgency DESC, r.created_at"""
        )
        requests = self.db.cursor.fetchall()
        
        if not requests:
            return False, "No relief requests found."
        
        # Add urgent requests to priority queue
        for request in requests:
            if request[4] >= 4:  # High urgency
                self.request_queue.add_item(-request[4], request)  # Negative for max-heap behavior
        
        result = "All Relief Requests (sorted by urgency):\n"
        result += "+----+------------+----------+---------+------------+----------------+----------------+----------------+----------------------+\n"
        result += "| ID | Item Type  | Quantity | Urgency | Status     | Description    | Requester      | Center         | Created              |\n"
        result += "+----+------------+----------+---------+------------+----------------+----------------+----------------+----------------------+\n"
        
        for request in requests:
            description = request[4] if request[4] else "N/A"
            result += f"| {request[0]:<2} | {request[1]:<10} | {request[2]:<8} | {request[3]:<7} | {request[5]:<12} | {description:<14} | {request[6]:<14} | {request[7]:<14} | {request[8]:<19} |\n"
        
        result += "+----+------------+----------+---------+------------+----------------+----------------+----------------+----------------------+\n"
        return True, result
    
    def process_urgent_requests(self):
        if self.request_queue.is_empty():
            return False, "No urgent requests in queue."
        
        processed_count = 0
        while not self.request_queue.is_empty():
            request = self.request_queue.pop_item()
            # Process the urgent request
            processed_count += 1
        
        return True, f"Processed {processed_count} urgent requests."
    
    def view_all_donations(self):
        self.db.cursor.execute(
            """SELECT d.id, d.item_type, d.quantity, d.description, d.status, u.name as donor_name, d.created_at
               FROM donations d
               JOIN users u ON d.donor_id = u.id
               ORDER BY d.created_at DESC"""
        )
        donations = self.db.cursor.fetchall()
        
        if not donations:
            return False, "No donations found."
        
        result = "All Donations:\n"
        result += "+----+------------+----------+------------+----------------+----------------+----------------------+\n"
        result += "| ID | Item Type  | Quantity | Status     | Description    | Donor          | Created              |\n"
        result += "+----+------------+----------+------------+----------------+----------------+----------------------+\n"
        
        for donation in donations:
            description = donation[3] if donation[3] else "N/A"
            result += f"| {donation[0]:<2} | {donation[1]:<10} | {donation[2]:<8} | {donation[4]:<12} | {description:<14} | {donation[5]:<14} | {donation[6]:<19} |\n"
        
        result += "+----+------------+----------+------------+----------------+----------------+----------------------+\n"
        return True, result
    
    def view_all_transporters(self):
        self.db.cursor.execute(
            """SELECT t.id, t.vehicle_type, t.capacity, t.location, t.available, u.name as transporter_name
               FROM transporters t
               JOIN users u ON t.user_id = u.id
               ORDER BY t.available DESC"""
        )
        transporters = self.db.cursor.fetchall()
        
        if not transporters:
            return False, "No transporters found."
        
        result = "All Transporters:\n"
        result += "+----+--------------+----------+----------------+------------+----------------+\n"
        result += "| ID | Vehicle Type | Capacity | Location       | Available  | Name           |\n"
        result += "+----+--------------+----------+----------------+------------+----------------+\n"
        
        for transporter in transporters:
            result += f"| {transporter[0]:<2} | {transporter[1]:<12} | {transporter[2]:<8} | {transporter[3]:<14} | {'Yes' if transporter[4] else 'No':<10} | {transporter[5]:<14} |\n"
        
        result += "+----+--------------+----------+----------------+------------+----------------+\n"
        return True, result
    
    def view_all_allocations(self):
        self.db.cursor.execute(
            """SELECT a.id, r.item_type as request_item, r.quantity as request_quantity, 
                      d.item_type as donation_item, d.quantity as donation_quantity,
                      u1.name as requester_name, u2.name as donor_name, u3.name as transporter_name,
                      a.status, a.created_at, a.delivery_date
               FROM allocations a
               JOIN relief_requests r ON a.request_id = r.id
               JOIN donations d ON a.donation_id = d.id
               JOIN users u1 ON r.requester_id = u1.id
               JOIN users u2 ON d.donor_id = u2.id
               LEFT JOIN transporters t ON a.transporter_id = t.id
               LEFT JOIN users u3 ON t.user_id = u3.id
               ORDER BY a.created_at DESC"""
        )
        allocations = self.db.cursor.fetchall()
        
        if not allocations:
            return False, "No allocations found."
        
        result = "All Allocations:\n"
        result += "+----+------------+------------+------------+----------------+----------------+----------------+------------+----------------------+----------------------+\n"
        result += "| ID | Request    | Donation   | Requester  | Donor          | Transporter    | Status     | Created              | Delivered            |\n"
        result += "+----+------------+------------+------------+----------------+----------------+----------------+------------+----------------------+----------------------+\n"
        
        for allocation in allocations:
            transporter = allocation[7] if allocation[7] else "N/A"
            delivered = allocation[10] if allocation[10] else "N/A"
            result += f"| {allocation[0]:<2} | {allocation[1]:<10} ({allocation[2]:<8}) | {allocation[3]:<10} ({allocation[4]:<8}) | {allocation[5]:<10} | {allocation[6]:<14} | {transporter:<14} | {allocation[8]:<10} | {allocation[9]:<19} | {delivered:<19} |\n"
        
        result += "+----+------------+------------+------------+----------------+----------------+----------------+------------+----------------------+----------------------+\n"
        return True, result
    
    def view_all_transactions(self):
        self.db.cursor.execute(
            """SELECT t.id, a.id as allocation_id, t.amount, t.status, t.created_at
               FROM transactions t
               JOIN allocations a ON t.allocation_id = a.id
               ORDER BY t.created_at DESC"""
        )
        transactions = self.db.cursor.fetchall()
        
        if not transactions:
            return False, "No transactions found."
        
        result = "All Transactions:\n"
        result += "+----+---------------+----------+------------+----------------------+\n"
        result += "| ID | Allocation ID | Amount   | Status     | Created              |\n"
        result += "+----+---------------+----------+------------+----------------------+\n"
        
        for transaction in transactions:
            result += f"| {transaction[0]:<2} | {transaction[1]:<13} | {transaction[2]:<8} | {transaction[3]:<10} | {transaction[4]:<19} |\n"
        
        result += "+----+---------------+----------+------------+----------------------+\n"
        return True, result
    
    def match_donations_to_requests(self):
        # Get all pending requests sorted by urgency (highest first)
        self.db.cursor.execute(
            "SELECT * FROM relief_requests WHERE status = 'pending' ORDER BY urgency DESC"
        )
        requests = self.db.cursor.fetchall()
        
        if not requests:
            return False, "No pending requests found."
        
        # Get all available donations
        self.db.cursor.execute(
            "SELECT * FROM donations WHERE status = 'available'"
        )
        donations = self.db.cursor.fetchall()
        
        if not donations:
            return False, "No available donations found."
        
        # Create a hash map for donations by item type
        donations_by_type = {}
        for donation in donations:
            item_type = donation[2]
            if item_type not in donations_by_type:
                donations_by_type[item_type] = []
            donations_by_type[item_type].append(donation)
        
        # Create a priority queue for requests by urgency
        request_queue = PriorityQueue()
        for request in requests:
            request_queue.add_item(-request[4], request)
        
        # Get available transporters
        self.db.cursor.execute(
            "SELECT * FROM transporters WHERE available = 1"
        )
        transporters = self.db.cursor.fetchall()
        
        if not transporters:
            return False, "No available transporters found."
        
        # Create a queue for transporters
        from data_structures import Queue
        transporter_queue = Queue()
        for transporter in transporters:
            transporter_queue.put(transporter)
        
        # Match donations to requests
        matched_count = 0
        while not request_queue.is_empty() and not transporter_queue.empty():
            request = request_queue.pop_item()
            item_type = request[2]
            quantity_needed = request[3]
            
            if item_type in donations_by_type:
                for i, donation in enumerate(donations_by_type[item_type]):
                    if donation[3] >= quantity_needed:
                        if transporter_queue.empty():
                            break
                        
                        transporter = transporter_queue.get()
                        
                        self.db.cursor.execute(
                            "INSERT INTO allocations (request_id, donation_id, transporter_id) VALUES (?, ?, ?)",
                            (request[0], donation[0], transporter[0])
                        )
                        allocation_id = self.db.cursor.lastrowid
                        
                        self.db.cursor.execute(
                            "UPDATE donations SET status = 'allocated' WHERE id = ?",
                            (donation[0],)
                        )
                        
                        self.db.cursor.execute(
                            "UPDATE relief_requests SET status = 'fulfilled' WHERE id = ?",
                            (request[0],)
                        )
                        
                        self.db.cursor.execute(
                            "UPDATE transporters SET available = 0 WHERE id = ?",
                            (transporter[0],)
                        )
                        
                        donations_by_type[item_type].pop(i)
                        if not donations_by_type[item_type]:
                            del donations_by_type[item_type]
                        
                        matched_count += 1
                        break
        
        self.db.conn.commit()
        
        if matched_count > 0:
            return True, f"Successfully matched {matched_count} requests to donations."
        else:
            return False, "No matches found between requests and donations."
    
    def add_location(self, name, address, latitude=None, longitude=None):
        try:
            self.db.cursor.execute(
                "INSERT INTO locations (name, address, latitude, longitude) VALUES (?, ?, ?, ?)",
                (name, address, latitude, longitude)
            )
            location_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            
            self.undo_stack.push({
                'action': 'add_location',
                'location_id': location_id
            })
            
            return True, f"Location '{name}' added successfully with ID: {location_id}."
        except Exception as e:
            return False, f"Error adding location: {str(e)}"
    
    def add_route(self, origin_id, destination_id, distance, estimated_time):
        try:
            self.db.cursor.execute(
                "INSERT INTO routes (origin_id, destination_id, distance, estimated_time) VALUES (?, ?, ?, ?)",
                (origin_id, destination_id, distance, estimated_time)
            )
            route_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            
            self.undo_stack.push({
                'action': 'add_route',
                'route_id': route_id
            })
            
            return True, f"Route added successfully with ID: {route_id}."
        except Exception as e:
            return False, f"Error adding route: {str(e)}"
    
    def calculate_shortest_route(self, origin_id, destination_id):
        # Build graph from routes
        graph = Graph()
        
        # Get all locations
        self.db.cursor.execute("SELECT * FROM locations")
        locations = self.db.cursor.fetchall()
        location_map = {loc[0]: loc[1] for loc in locations}
        
        # Add all locations as nodes
        for location in locations:
            graph.add_node(location[0])
        
        # Get all routes
        self.db.cursor.execute("SELECT * FROM routes")
        routes = self.db.cursor.fetchall()
        
        # Add all routes as edges
        for route in routes:
            origin = route[1]
            destination = route[2]
            distance = route[3]
            graph.add_edge(origin, destination, distance)
        
        # Calculate shortest path
        path, distance = graph.dijkstra(origin_id, destination_id)
        
        if path is None:
            return False, "No route found between the specified locations."
        
        # Format the result
        path_names = [location_map[node_id] for node_id in path]
        result = f"Shortest route from {location_map[origin_id]} to {location_map[destination_id]}:\n"
        result += f"Path: {' -> '.join(path_names)}\n"
        result += f"Total distance: {distance} units"
        
        return True, result
    
    def process_transporter_payments(self):
        # Get all delivered allocations with pending transactions
        self.db.cursor.execute(
            """SELECT t.id, t.allocation_id, t.amount, u.name as transporter_name, u.contact_info
               FROM transactions t
               JOIN allocations a ON t.allocation_id = a.id
               JOIN transporters tr ON a.transporter_id = tr.id
               JOIN users u ON tr.user_id = u.id
               WHERE t.status = 'pending' AND a.status = 'delivered'"""
        )
        transactions = self.db.cursor.fetchall()
        
        if not transactions:
            return False, "No pending payments for delivered allocations."
        
        # Process each transaction
        processed_count = 0
        for transaction in transactions:
            try:
                self.db.cursor.execute(
                    "UPDATE transactions SET status = 'completed' WHERE id = ?",
                    (transaction[0],)
                )
                processed_count += 1
            except Exception as e:
                print(f"Error processing transaction {transaction[0]}: {str(e)}")
        
        self.db.conn.commit()
        
        if processed_count > 0:
            return True, f"Successfully processed payments for {processed_count} transporters."
        else:
            return False, "No payments were processed."
    
    def backup_data(self):
        try:
            filename = self.db.backup_to_json()
            return True, f"Data backed up successfully to {filename}."
        except Exception as e:
            return False, f"Error backing up data: {str(e)}"
    
    def restore_data(self, filename):
        import os
        if not os.path.exists(filename):
            return False, f"Backup file {filename} does not exist."
        
        try:
            self.db.restore_from_json(filename)
            return True, f"Data restored successfully from {filename}."
        except Exception as e:
            return False, f"Error restoring data: {str(e)}"
    
    def undo_last_action(self):
        if self.undo_stack.is_empty():
            return False, "No actions to undo."
        
        last_action = self.undo_stack.pop()
        
        if last_action['action'] == 'verify_user':
            try:
                self.db.cursor.execute(
                    "UPDATE users SET verified = 0 WHERE id = ?",
                    (last_action['user_id'],)
                )
                self.db.conn.commit()
                return True, "Successfully undone: User verification."
            except Exception as e:
                return False, f"Error undoing user verification: {str(e)}"
        
        elif last_action['action'] == 'add_location':
            try:
                self.db.cursor.execute(
                    "DELETE FROM locations WHERE id = ?",
                    (last_action['location_id'],)
                )
                self.db.conn.commit()
                return True, "Successfully undone: Location addition."
            except Exception as e:
                return False, f"Error undoing location addition: {str(e)}"
        
        elif last_action['action'] == 'add_route':
            try:
                self.db.cursor.execute(
                    "DELETE FROM routes WHERE id = ?",
                    (last_action['route_id'],)
                )
                self.db.conn.commit()
                return True, "Successfully undone: Route addition."
            except Exception as e:
                return False, f"Error undoing route addition: {str(e)}"
        
        return False, "Unknown action to undo."