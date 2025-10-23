import os
import sys
import time
from datetime import datetime

from database import Database
from auth import AuthSystem
from requester import ReliefRequester
from donor import DonorHelper
from admin import Admin

class DisasterReliefApp:
    def __init__(self):
        self.db = Database()
        self.auth_system = AuthSystem(self.db)
        self.requester = ReliefRequester(self.db, self.auth_system)
        self.donor_helper = DonorHelper(self.db, self.auth_system)
        self.admin = Admin(self.db, self.auth_system)
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def pause(self):
        input("\nPress Enter to continue...")
    
    def print_header(self, title):
        self.clear_screen()
        print("=" * 80)
        print(f"{title:^80}")
        print("=" * 80)
        print()
    
    def print_footer(self):
        print("\n" + "=" * 80)
    
    def show_main_menu(self):
        self.print_header("""
╔═══════════════════════════════════════════════════╗
║                                                   ║
║   ███████╗      █████╗      ██████╗      █████╗   ║
║   ██╔════╝     ██╔══██╗     ██╔══██╗    ██╔══██╗  ║
║   ███████╗     ███████║     ██████╔╝    ███████║  ║
║        ██║     ██╔══██║     ██╔══██╗    ██╔══██║  ║
║   ███████║     ██║  ██║     ██║  ██║    ██║  ██║  ║
║   ╚══════╝     ╚═╝  ╚═╝     ╚═╝  ╚═╝    ╚═╝  ╚═╝  ║
║                                                   ║
║                       -  Smart Aid Relief App     ║
╚═══════════════════════════════════════════════════╝
    """)
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        self.print_footer()
        choice = input("Enter your choice: ")
        return choice
    
    def show_login_menu(self):
        self.print_header("LOGIN")
        username = input("Username: ")
        password = input("Password: ")
        self.print_footer()
        return username, password
    
    def show_register_menu(self):
        self.print_header("REGISTER")
        username = input("Username: ")
        password = input("Password: ")
        
        print("\nSelect your role:")
        print("1. Relief Requester")
        print("2. Donor/Helper")
        print("3. Admin")
        role_choice = input("Enter your choice: ")
        
        if role_choice == '1':
            role = 'requester'
        elif role_choice == '2':
            role = 'donor'
        elif role_choice == '3':
            role = 'admin'
        else:
            print("Invalid choice. Defaulting to Donor/Helper.")
            role = 'donor'
        
        name = input("Full Name: ")
        contact_info = input("Contact Information (optional): ")
        
        self.print_footer()
        return username, password, role, name, contact_info if contact_info else None
    
    def show_requester_menu(self):
        self.print_header("RELIEF REQUESTER MENU")
        print("1. Create Relief Center")
        print("2. Create Relief Request")
        print("3. View My Relief Centers")
        print("4. View My Relief Requests")
        print("5. Search Request")
        print("6. Undo Last Action")
        print("7. Logout")
        self.print_footer()
        choice = input("Enter your choice: ")
        return choice
    
    def show_donor_menu(self):
        self.print_header("DONOR/HELPER MENU")
        print("1. Create Donation")
        print("2. Register as Transporter")
        print("3. View My Donations")
        print("4. View My Transporter Profile")
        print("5. Update Transporter Availability")
        print("6. View Delivery Orders")
        print("7. Process Next Delivery")
        print("8. Search Donation")
        print("9. Update Delivery Status")
        print("10. Undo Last Action")
        print("11. Logout")
        self.print_footer()
        choice = input("Enter your choice: ")
        return choice
    
    def show_admin_menu(self):
        self.print_header("ADMIN MENU")
        print("1. Verify User")
        print("2. View Unverified Users")
        print("3. View All Users")
        print("4. View All Relief Centers")
        print("5. View All Relief Requests")
        print("6. Process Urgent Requests")
        print("7. View All Donations")
        print("8. View All Transporters")
        print("9. View All Allocations")
        print("10. View All Transactions")
        print("11. Match Donations to Requests")
        print("12. Add Location")
        print("13. Add Route")
        print("14. Calculate Shortest Route")
        print("15. Process Transporter Payments")
        print("16. Backup Data")
        print("17. Restore Data")
        print("18. Undo Last Action")
        print("19. Logout")
        self.print_footer()
        choice = input("Enter your choice: ")
        return choice
    
    def handle_requester_menu(self, choice):
        if choice == '1':  # Create Relief Center
            self.print_header("CREATE RELIEF CENTER")
            name = input("Center Name: ")
            location = input("Location: ")
            capacity = input("Capacity (optional): ")
            current_population = input("Current Population (optional): ")
            
            success, message = self.requester.create_relief_center(
                name, 
                location,
                int(capacity) if capacity else None,
                int(current_population) if current_population else None
            )
            
            print(message)
            self.pause()
        
        elif choice == '2':  # Create Relief Request
            self.print_header("CREATE RELIEF REQUEST")
            print("Item Types: food, medicine, vehicle, clothes, shelter, water, other")
            item_type = input("Item Type: ")
            quantity = int(input("Quantity: "))
            urgency = int(input("Urgency (1-5, where 5 is most urgent): "))
            description = input("Description (optional): ")
            
            success, message = self.requester.create_request(
                item_type, 
                quantity, 
                urgency, 
                description if description else None
            )
            
            print(message)
            self.pause()
        
        elif choice == '3':  # View My Relief Centers
            self.print_header("MY RELIEF CENTERS")
            success, message = self.requester.view_my_centers()
            print(message)
            self.pause()
        
        elif choice == '4':  # View My Relief Requests
            self.print_header("MY RELIEF REQUESTS")
            success, message = self.requester.view_my_requests()
            print(message)
            self.pause()
        
        elif choice == '5':  # Search Request
            self.print_header("SEARCH REQUEST")
            request_id = int(input("Enter Request ID to search: "))
            success, message = self.requester.search_request(request_id)
            print(message)
            self.pause()
        
        elif choice == '6':  # Undo Last Action
            self.print_header("UNDO LAST ACTION")
            success, message = self.requester.undo_last_action()
            print(message)
            self.pause()
        
        elif choice == '7':  # Logout
            success, message = self.auth_system.logout()
            print(message)
            self.pause()
            return False
        
        else:
            print("Invalid choice. Please try again.")
            self.pause()
        
        return True
    
    def handle_donor_menu(self, choice):
        if choice == '1':  # Create Donation
            self.print_header("CREATE DONATION")
            print("Item Types: food, medicine, vehicle, clothes, shelter, water, other")
            item_type = input("Item Type: ")
            quantity = int(input("Quantity: "))
            description = input("Description (optional): ")
            
            success, message = self.donor_helper.create_donation(
                item_type, 
                quantity, 
                description if description else None
            )
            
            print(message)
            self.pause()
        
        elif choice == '2':  # Register as Transporter
            self.print_header("REGISTER AS TRANSPORTER")
            vehicle_type = input("Vehicle Type: ")
            capacity = int(input("Capacity: "))
            location = input("Current Location: ")
            
            success, message = self.donor_helper.register_as_transporter(
                vehicle_type, 
                capacity, 
                location
            )
            
            print(message)
            self.pause()
        
        elif choice == '3':  # View My Donations
            self.print_header("MY DONATIONS")
            success, message = self.donor_helper.view_my_donations()
            print(message)
            self.pause()
        
        elif choice == '4':  # View My Transporter Profile
            self.print_header("MY TRANSPORTER PROFILE")
            success, message = self.donor_helper.view_my_transporter_profile()
            print(message)
            self.pause()
        
        elif choice == '5':  # Update Transporter Availability
            self.print_header("UPDATE TRANSPORTER AVAILABILITY")
            print("1. Available")
            print("2. Not Available")
            avail_choice = input("Enter your choice: ")
            
            if avail_choice == '1':
                available = True
            elif avail_choice == '2':
                available = False
            else:
                print("Invalid choice.")
                self.pause()
                return True
            
            success, message = self.donor_helper.update_transporter_availability(available)
            print(message)
            self.pause()
        
        elif choice == '6':  # View Delivery Orders
            self.print_header("DELIVERY ORDERS")
            success, message = self.donor_helper.view_delivery_orders()
            print(message)
            self.pause()
        
        elif choice == '7':  # Process Next Delivery
            self.print_header("PROCESS NEXT DELIVERY")
            success, message = self.donor_helper.process_next_delivery()
            print(message)
            self.pause()
        
        elif choice == '8':  # Search Donation
            self.print_header("SEARCH DONATION")
            donation_id = int(input("Enter Donation ID to search: "))
            success, message = self.donor_helper.search_donation(donation_id)
            print(message)
            self.pause()
        
        elif choice == '9':  # Update Delivery Status
            self.print_header("UPDATE DELIVERY STATUS")
            
            # First show the delivery orders
            success, message = self.donor_helper.view_delivery_orders()
            print(message)
            
            allocation_id = input("\nEnter Allocation ID to update: ")
            print("Status Options: pending, in_transit, delivered")
            status = input("Enter new status: ")
            
            success, message = self.donor_helper.update_delivery_status(int(allocation_id), status)
            print(message)
            self.pause()
        
        elif choice == '10':  # Undo Last Action
            self.print_header("UNDO LAST ACTION")
            success, message = self.donor_helper.undo_last_action()
            print(message)
            self.pause()
        
        elif choice == '11':  # Logout
            success, message = self.auth_system.logout()
            print(message)
            self.pause()
            return False
        
        else:
            print("Invalid choice. Please try again.")
            self.pause()
        
        return True
    
    def handle_admin_menu(self, choice):
        if choice == '1':  # Verify User
            self.print_header("VERIFY USER")
            
            # First show unverified users
            success, message = self.admin.view_unverified_users()
            print(message)
            
            user_id = input("\nEnter User ID to verify: ")
            
            success, message = self.admin.verify_user(int(user_id))
            print(message)
            self.pause()
        
        elif choice == '2':  # View Unverified Users
            self.print_header("UNVERIFIED USERS")
            success, message = self.admin.view_unverified_users()
            print(message)
            self.pause()
        
        elif choice == '3':  # View All Users
            self.print_header("ALL USERS")
            success, message = self.admin.view_all_users()
            print(message)
            self.pause()
        
        elif choice == '4':  # View All Relief Centers
            self.print_header("ALL RELIEF CENTERS")
            success, message = self.admin.view_all_relief_centers()
            print(message)
            self.pause()
        
        elif choice == '5':  # View All Relief Requests
            self.print_header("ALL RELIEF REQUESTS")
            success, message = self.admin.view_all_requests()
            print(message)
            self.pause()
        
        elif choice == '6':  # Process Urgent Requests
            self.print_header("PROCESS URGENT REQUESTS")
            success, message = self.admin.process_urgent_requests()
            print(message)
            self.pause()
        
        elif choice == '7':  # View All Donations
            self.print_header("ALL DONATIONS")
            success, message = self.admin.view_all_donations()
            print(message)
            self.pause()
        
        elif choice == '8':  # View All Transporters
            self.print_header("ALL TRANSPORTERS")
            success, message = self.admin.view_all_transporters()
            print(message)
            self.pause()
        
        elif choice == '9':  # View All Allocations
            self.print_header("ALL ALLOCATIONS")
            success, message = self.admin.view_all_allocations()
            print(message)
            self.pause()
        
        elif choice == '10':  # View All Transactions
            self.print_header("ALL TRANSACTIONS")
            success, message = self.admin.view_all_transactions()
            print(message)
            self.pause()
        
        elif choice == '11':  # Match Donations to Requests
            self.print_header("MATCH DONATIONS TO REQUESTS")
            success, message = self.admin.match_donations_to_requests()
            print(message)
            self.pause()
        
        elif choice == '12':  # Add Location
            self.print_header("ADD LOCATION")
            name = input("Location Name: ")
            address = input("Address: ")
            latitude = input("Latitude (optional): ")
            longitude = input("Longitude (optional): ")
            
            success, message = self.admin.add_location(
                name, 
                address,
                float(latitude) if latitude else None,
                float(longitude) if longitude else None
            )
            
            print(message)
            self.pause()
        
        elif choice == '13':  # Add Route
            self.print_header("ADD ROUTE")
            
            # First show all locations
            self.db.cursor.execute("SELECT * FROM locations")
            locations = self.db.cursor.fetchall()
            
            if not locations:
                print("No locations found. Please add locations first.")
                self.pause()
                return True
            
            print("\nAvailable Locations:")
            for loc in locations:
                print(f"ID: {loc[0]}, Name: {loc[1]}, Address: {loc[2]}")
            
            origin_id = int(input("\nEnter Origin Location ID: "))
            destination_id = int(input("Enter Destination Location ID: "))
            distance = float(input("Distance (in km): "))
            estimated_time = float(input("Estimated Time (in hours): "))
            
            success, message = self.admin.add_route(
                origin_id, 
                destination_id, 
                distance, 
                estimated_time
            )
            
            print(message)
            self.pause()
        
        elif choice == '14':  # Calculate Shortest Route
            self.print_header("CALCULATE SHORTEST ROUTE")
            
            # First show all locations
            self.db.cursor.execute("SELECT * FROM locations")
            locations = self.db.cursor.fetchall()
            
            if not locations:
                print("No locations found. Please add locations first.")
                self.pause()
                return True
            
            print("\nAvailable Locations:")
            for loc in locations:
                print(f"ID: {loc[0]}, Name: {loc[1]}, Address: {loc[2]}")
            
            origin_id = int(input("\nEnter Origin Location ID: "))
            destination_id = int(input("Enter Destination Location ID: "))
            
            success, message = self.admin.calculate_shortest_route(origin_id, destination_id)
            print(message)
            self.pause()
        
        elif choice == '15':  # Process Transporter Payments
            self.print_header("PROCESS TRANSPORTER PAYMENTS")
            success, message = self.admin.process_transporter_payments()
            print(message)
            self.pause()
        
        elif choice == '16':  # Backup Data
            self.print_header("BACKUP DATA")
            success, message = self.admin.backup_data()
            print(message)
            self.pause()
        
        elif choice == '17':  # Restore Data
            self.print_header("RESTORE DATA")
            filename = input("Enter backup filename: ")
            
            success, message = self.admin.restore_data(filename)
            print(message)
            self.pause()
        
        elif choice == '18':  # Undo Last Action
            self.print_header("UNDO LAST ACTION")
            success, message = self.admin.undo_last_action()
            print(message)
            self.pause()
        
        elif choice == '19':  # Logout
            success, message = self.auth_system.logout()
            print(message)
            self.pause()
            return False
        
        else:
            print("Invalid choice. Please try again.")
            self.pause()
        
        return True
    
    def run(self):
        while True:
            if not self.auth_system.is_logged_in():
                choice = self.show_main_menu()
                
                if choice == '1':  # Login
                    username, password = self.show_login_menu()
                    success, message = self.auth_system.login(username, password)
                    print(message)
                    self.pause()
                
                elif choice == '2':  # Register
                    username, password, role, name, contact_info = self.show_register_menu()
                    success, message = self.auth_system.register(username, password, role, name, contact_info)
                    print(message)
                    self.pause()
                
                elif choice == '3':  # Exit
                    self.print_header("EXIT")
                    print("Thank you for using the Disaster Relief Management System. Goodbye!")
                    self.print_footer()
                    self.db.close()
                    break
                
                else:
                    print("Invalid choice. Please try again.")
                    self.pause()
            
            else:
                user = self.auth_system.get_current_user()
                
                if user['role'] == 'requester':
                    while True:
                        choice = self.show_requester_menu()
                        if not self.handle_requester_menu(choice):
                            break
                
                elif user['role'] == 'donor':
                    while True:
                        choice = self.show_donor_menu()
                        if not self.handle_donor_menu(choice):
                            break
                
                elif user['role'] == 'admin':
                    while True:
                        choice = self.show_admin_menu()
                        if not self.handle_admin_menu(choice):
                            break

if __name__ == "__main__":
    app = DisasterReliefApp()
    app.run()