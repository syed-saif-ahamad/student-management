import os
import sys
import django
from datetime import datetime, date, time
from decimal import Decimal, InvalidOperation

# Initialize Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sms_project.settings')
django.setup()

# Import models
from placements.models import PlacementDrive
from students.models import Student
from django.db.models import Max, Avg, Q
from django.utils import timezone


# ─────────────────────────────────────────────────────────────
# Helper Input Validation Functions
# ─────────────────────────────────────────────────────────────

def get_string_input(prompt, default=None):
    """Prompt for a non-empty string, with optional default value."""
    while True:
        val = input(prompt).strip()
        if not val:
            if default is not None:
                return default
            print("\033[91mError: This field cannot be empty. Please enter a value.\033[0m")
            continue
        return val


def get_decimal_input(prompt, min_val=None, max_val=None, default=None):
    """Prompt for a decimal number with range validation and default support."""
    while True:
        val = input(prompt).strip()
        if not val:
            if default is not None:
                return default
            print("\033[91mError: Please enter a numeric value.\033[0m")
            continue
        try:
            dec_val = Decimal(val)
            if min_val is not None and dec_val < min_val:
                print(f"\033[91mError: Value must be at least {min_val}.\033[0m")
                continue
            if max_val is not None and dec_val > max_val:
                print(f"\033[91mError: Value must be at most {max_val}.\033[0m")
                continue
            return dec_val
        except InvalidOperation:
            print("\033[91mError: Invalid decimal format. Please enter a number (e.g. 10.50).\033[0m")


def get_int_input(prompt, min_val=None, max_val=None, default=None):
    """Prompt for an integer with range validation and default support."""
    while True:
        val = input(prompt).strip()
        if not val:
            if default is not None:
                return default
            print("\033[91mError: Please enter an integer.\033[0m")
            continue
        try:
            int_val = int(val)
            if min_val is not None and int_val < min_val:
                print(f"\033[91mError: Value must be at least {min_val}.\033[0m")
                continue
            if max_val is not None and int_val > max_val:
                print(f"\033[91mError: Value must be at most {max_val}.\033[0m")
                continue
            return int_val
        except ValueError:
            print("\033[91mError: Invalid format. Please enter a valid integer.\033[0m")


def get_date_input(prompt, default=None):
    """Prompt for a date in YYYY-MM-DD format."""
    while True:
        val = input(prompt).strip()
        if not val:
            if default is not None:
                return default
            print("\033[91mError: Date is required.\033[0m")
            continue
        try:
            return datetime.strptime(val, "%Y-%m-%d").date()
        except ValueError:
            print("\033[91mError: Invalid date format. Use YYYY-MM-DD (e.g. 2026-07-15).\033[0m")


def get_time_input(prompt, default=None):
    """Prompt for time in HH:MM (24-hour) format."""
    while True:
        val = input(prompt).strip()
        if not val:
            if default is not None:
                return default
            print("\033[91mError: Time is required.\033[0m")
            continue
        try:
            return datetime.strptime(val, "%H:%M").time()
        except ValueError:
            print("\033[91mError: Invalid time format. Use 24-hour format HH:MM (e.g. 14:30 or 09:00).\033[0m")


def get_datetime_input(prompt, default=None):
    """Prompt for datetime in YYYY-MM-DD HH:MM format and return aware datetime."""
    while True:
        val = input(prompt).strip()
        if not val:
            if default is not None:
                return default
            print("\033[91mError: Date and time are required.\033[0m")
            continue
        try:
            naive_dt = datetime.strptime(val, "%Y-%m-%d %H:%M")
            return timezone.make_aware(naive_dt)
        except ValueError:
            print("\033[91mError: Invalid format. Use YYYY-MM-DD HH:MM (e.g. 2026-07-14 18:00).\033[0m")


# ─────────────────────────────────────────────────────────────
# Menu Options Implementation
# ─────────────────────────────────────────────────────────────

def add_placement_drive():
    print("\n\033[94m==========================================")
    print("        ADD NEW PLACEMENT DRIVE")
    print("==========================================\033[0m")
    
    company_name = get_string_input("Company Name: ")
    job_role = get_string_input("Job Role: ")
    drive_date = get_date_input("Drive Date (YYYY-MM-DD): ")
    drive_time = get_time_input("Drive Time (HH:MM in 24-hr): ")
    venue = get_string_input("Venue (Location): ")
    package = get_decimal_input("Package (CTC in LPA, e.g. 12.5): ", min_val=Decimal('0.00'))
    min_cgpa = get_decimal_input("Minimum CGPA Required (0.0 - 10.0): ", min_val=Decimal('0.0'), max_val=Decimal('10.0'))
    max_backlogs = get_int_input("Maximum Backlogs Allowed: ", min_val=0, default=0)
    deadline = get_datetime_input("Registration Deadline (YYYY-MM-DD HH:MM): ")
    description = input("Job Description (Optional): ").strip()
    
    # Save to Django database
    drive = PlacementDrive.objects.create(
        company_name=company_name,
        job_role=job_role,
        drive_date=drive_date,
        drive_time=drive_time,
        location=venue,
        package=package,
        min_cgpa=min_cgpa,
        max_backlogs=max_backlogs,
        application_deadline=deadline,
        company_description=description,
        status=PlacementDrive.STATUS_UPCOMING
    )
    
    print(f"\n\033[92mSuccess: Placement drive for '{company_name}' ({job_role}) created successfully!\033[0m")


def display_drives_table(drives):
    """Draw a neat table of placement drives."""
    if not drives:
        print("\033[93mNo placement drives found.\033[0m")
        return

    # Header and divider lines
    header = f"{'ID':<4} | {'Company Name':<20} | {'Job Role':<20} | {'Date':<10} | {'Time':<8} | {'Venue':<15} | {'Package':<8} | {'Min CGPA':<8} | {'Deadline':<16}"
    divider = "-" * len(header)
    
    print(divider)
    print(header)
    print(divider)
    
    for d in drives:
        time_str = d.drive_time.strftime("%H:%M") if d.drive_time else "N/A"
        date_str = d.drive_date.strftime("%Y-%m-%d") if d.drive_date else "N/A"
        deadline_str = d.application_deadline.strftime("%Y-%m-%d %H:%M") if d.application_deadline else "N/A"
        
        # Truncate strings to fit columns
        comp = d.company_name[:20]
        role = d.job_role[:20]
        ven = d.location[:15]
        
        print(f"{d.id:<4} | {comp:<20} | {role:<20} | {date_str:<10} | {time_str:<8} | {ven:<15} | {f'{d.package} LPA':<8} | {d.min_cgpa:<8} | {deadline_str:<16}")
    
    print(divider)


def view_all_drives():
    print("\n\033[94m==========================================")
    print("        ALL PLACEMENT DRIVES")
    print("==========================================\033[0m")
    drives = PlacementDrive.objects.all().order_by('drive_date')
    display_drives_table(drives)


def search_placement_drive():
    print("\n\033[94m==========================================")
    print("        SEARCH PLACEMENT DRIVE")
    print("==========================================\033[0m")
    search_term = input("Enter company name to search: ").strip()
    if not search_term:
        print("\033[91mError: Search query cannot be empty.\033[0m")
        return
        
    drives = PlacementDrive.objects.filter(company_name__icontains=search_term).order_by('drive_date')
    display_drives_table(drives)


def update_placement_drive():
    print("\n\033[94m==========================================")
    print("        UPDATE PLACEMENT DRIVE")
    print("==========================================\033[0m")
    
    search_term = input("Enter company name to update: ").strip()
    if not search_term:
        print("\033[91mError: Company name cannot be empty.\033[0m")
        return
        
    drives = PlacementDrive.objects.filter(company_name__icontains=search_term)
    if not drives.exists():
        print(f"\033[91mNo drives found matching company '{search_term}'.\033[0m")
        return
        
    print("\nMatching Drives:")
    display_drives_table(drives)
    
    drive_id = get_int_input("\nEnter the ID of the drive you want to update: ")
    try:
        drive = PlacementDrive.objects.get(pk=drive_id)
    except PlacementDrive.DoesNotExist:
        print("\033[91mError: Drive with that ID does not exist.\033[0m")
        return
        
    print(f"\nUpdating drive for '{drive.company_name}' ({drive.job_role}).")
    print("\033[90m(Press Enter to keep current value)\033[0m\n")
    
    drive.company_name = get_string_input(f"Company Name [{drive.company_name}]: ", default=drive.company_name)
    drive.job_role = get_string_input(f"Job Role [{drive.job_role}]: ", default=drive.job_role)
    drive.drive_date = get_date_input(f"Drive Date ({drive.drive_date}) [YYYY-MM-DD]: ", default=drive.drive_date)
    drive.drive_time = get_time_input(f"Drive Time ({drive.drive_time}) [HH:MM]: ", default=drive.drive_time)
    drive.location = get_string_input(f"Venue (Location) [{drive.location}]: ", default=drive.location)
    drive.package = get_decimal_input(f"Package ({drive.package} LPA) [LPA]: ", min_val=Decimal('0.00'), default=drive.package)
    drive.min_cgpa = get_decimal_input(f"Minimum CGPA ({drive.min_cgpa}): ", min_val=Decimal('0.0'), max_val=Decimal('10.0'), default=drive.min_cgpa)
    drive.max_backlogs = get_int_input(f"Max Backlogs Allowed ({drive.max_backlogs}): ", min_val=0, default=drive.max_backlogs)
    
    deadline_str = drive.application_deadline.strftime("%Y-%m-%d %H:%M")
    drive.application_deadline = get_datetime_input(f"Deadline ({deadline_str}) [YYYY-MM-DD HH:MM]: ", default=drive.application_deadline)
    
    status_choices = dict(PlacementDrive.STATUS_CHOICES)
    print(f"\nStatus Choices: {', '.join([f'{k} ({v})' for k, v in status_choices.items()])}")
    while True:
        status_input = input(f"Status [{drive.status}]: ").strip()
        if not status_input:
            break
        if status_input in status_choices:
            drive.status = status_input
            break
        print(f"\033[91mError: Status must be one of {list(status_choices.keys())}.\033[0m")
        
    drive.save()
    print(f"\n\033[92mSuccess: Placement drive for '{drive.company_name}' updated successfully!\033[0m")


def delete_placement_drive():
    print("\n\033[94m==========================================")
    print("        DELETE PLACEMENT DRIVE")
    print("==========================================\033[0m")
    
    search_term = input("Enter company name of drive to delete: ").strip()
    if not search_term:
        print("\033[91mError: Company name cannot be empty.\033[0m")
        return
        
    drives = PlacementDrive.objects.filter(company_name__icontains=search_term)
    if not drives.exists():
        print(f"\033[91mNo drives found matching company '{search_term}'.\033[0m")
        return
        
    print("\nMatching Drives:")
    display_drives_table(drives)
    
    drive_id = get_int_input("\nEnter the ID of the drive you want to delete: ")
    try:
        drive = PlacementDrive.objects.get(pk=drive_id)
    except PlacementDrive.DoesNotExist:
        print("\033[91mError: Drive with that ID does not exist.\033[0m")
        return
        
    confirm = input(f"Are you sure you want to delete the placement drive for '{drive.company_name}' ({drive.job_role})? (yes/no): ").strip().lower()
    if confirm == 'yes':
        company_name = drive.company_name
        drive.delete()
        print(f"\n\033[92mSuccess: Placement drive for '{company_name}' deleted successfully!\033[0m")
    else:
        print("\nDeletion cancelled.")


def show_eligible_students():
    print("\n\033[94m==========================================")
    print("        SHOW ELIGIBLE STUDENTS")
    print("==========================================\033[0m")
    
    print("How would you like to view eligibility?")
    print("1. Enter a custom CGPA threshold")
    print("2. Check eligibility for an existing Placement Drive")
    choice = input("Enter choice (1-2): ").strip()
    
    students = Student.objects.all()
    eligible_students = []
    
    if choice == '1':
        cgpa_thresh = get_decimal_input("Enter required minimum CGPA (0.0 to 10.0): ", min_val=Decimal('0.0'), max_val=Decimal('10.0'))
        eligible_students = [s for s in students if s.cgpa >= cgpa_thresh]
        criteria_msg = f"CGPA >= {cgpa_thresh}"
    elif choice == '2':
        drives = PlacementDrive.objects.all()
        if not drives.exists():
            print("\033[91mNo placement drives exist in the database yet.\033[0m")
            return
            
        print("\nSelect a Drive:")
        display_drives_table(drives)
        drive_id = get_int_input("\nEnter the ID of the drive: ")
        try:
            drive = PlacementDrive.objects.get(pk=drive_id)
        except PlacementDrive.DoesNotExist:
            print("\033[91mError: Drive not found.\033[0m")
            return
            
        # Academic Eligibility checks both CGPA and Backlogs
        eligible_students = [
            s for s in students 
            if s.cgpa >= drive.min_cgpa and s.backlog_count <= drive.max_backlogs
        ]
        criteria_msg = f"academic criteria of '{drive.company_name}' (CGPA >= {drive.min_cgpa}, Backlogs <= {drive.max_backlogs})"
    else:
        print("\033[91mInvalid choice. Returning to menu.\033[0m")
        return

    # Display results
    if not eligible_students:
        print(f"\n\033[93mNo students are eligible based on the {criteria_msg}.\033[0m")
        return
        
    print(f"\n\033[92mEligible Students ({len(eligible_students)} found) for {criteria_msg}:\033[0m")
    print("-" * 80)
    print(f"{'Roll No':<10} | {'Name':<22} | {'Department':<22} | {'CGPA':<6} | {'Backlogs':<8}")
    print("-" * 80)
    for s in eligible_students:
        print(f"{s.roll_no:<10} | {s.name[:22]:<22} | {s.department[:22]:<22} | {s.cgpa:<6} | {s.backlog_count:<8}")
    print("-" * 80)


def placement_statistics():
    print("\n\033[94m==========================================")
    print("        PLACEMENT STATISTICS")
    print("==========================================\033[0m")
    
    total_companies = PlacementDrive.objects.values('company_name').distinct().count()
    highest_package = PlacementDrive.objects.aggregate(max_pkg=Max('package'))['max_pkg'] or Decimal('0.00')
    average_package = PlacementDrive.objects.aggregate(avg_pkg=Avg('package'))['avg_pkg'] or Decimal('0.00')
    
    # Format decimal to standard 2 decimal places
    highest_package = round(highest_package, 2)
    average_package = round(average_package, 2)
    
    # Upcoming drives (today's date or later)
    upcoming_count = PlacementDrive.objects.filter(
        Q(status=PlacementDrive.STATUS_UPCOMING) | Q(drive_date__gte=date.today())
    ).distinct().count()
    
    print(f"Total Companies Registered : {total_companies}")
    print(f"Highest Package Offered    : {highest_package} LPA")
    print(f"Average Package Offered    : {average_package} LPA")
    print(f"Upcoming Placement Drives  : {upcoming_count}")
    print("-" * 42)


# ─────────────────────────────────────────────────────────────
# Main Loop Interface
# ─────────────────────────────────────────────────────────────

def main():
    while True:
        print("\n\033[95m==========================================")
        print("     PLACEMENT MANAGEMENT SYSTEM MENU")
        print("==========================================\033[0m")
        print("1. Add Placement Drive")
        print("2. View All Placement Drives")
        print("3. Search Placement Drive")
        print("4. Update Placement Drive")
        print("5. Delete Placement Drive")
        print("6. Show Eligible Students")
        print("7. Placement Statistics")
        print("8. Exit")
        print("==========================================")
        
        choice = input("Enter your option (1-8): ").strip()
        
        if choice == '1':
            add_placement_drive()
        elif choice == '2':
            view_all_drives()
        elif choice == '3':
            search_placement_drive()
        elif choice == '4':
            update_placement_drive()
        elif choice == '5':
            delete_placement_drive()
        elif choice == '6':
            show_eligible_students()
        elif choice == '7':
            placement_statistics()
        elif choice == '8':
            print("\nReturning to the main Student Management System menu...")
            break
        else:
            print("\033[91mInvalid option. Please enter a number between 1 and 8.\033[0m")


if __name__ == '__main__':
    main()
