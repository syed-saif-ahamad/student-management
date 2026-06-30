import os
import sys

def main():
    while True:
        print("\n\033[96m==========================================")
        print("    STUDENT MANAGEMENT SYSTEM MAIN MENU")
        print("==========================================\033[0m")
        print("1. Start Web Server (Access Dashboard & Portals)")
        print("2. Run Placement Management Module (Console CLI)")
        print("3. Exit")
        print("==========================================")
        
        choice = input("Enter your choice (1-3): ").strip()
        
        if choice == '1':
            print("\nStarting Django Development Server...")
            print("Access the dashboard at http://127.0.0.1:8000/")
            print("Press Ctrl+C to stop the server and return to this menu.\n")
            try:
                # Set USE_SQLITE environment variable to use the local database
                os.environ['USE_SQLITE'] = 'True'
                # Launch runserver using the virtual environment python
                os.system("venv\\Scripts\\python.exe manage.py runserver")
            except KeyboardInterrupt:
                print("\nServer stopped.")
        elif choice == '2':
            # Run placement menu
            try:
                os.environ['USE_SQLITE'] = 'True'
                os.system("venv\\Scripts\\python.exe placement_menu.py")
            except KeyboardInterrupt:
                print("\nPlacement Management Module terminated.")
        elif choice == '3':
            print("\nExiting Student Management System. Goodbye!")
            break
        else:
            print("\033[91mInvalid choice, please try again.\033[0m")

if __name__ == '__main__':
    main()
