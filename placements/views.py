from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Avg, Max, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import faculty_required, student_required
from students.models import Student

from .forms import PlacementDriveForm, ApplicationStatusForm
from .models import PlacementDrive, PlacementApplication, PlacementNotification


# ─────────────────────────────────────────────────────────────
# Faculty Portal Views (RBAC: Faculty/Admin only)
# ─────────────────────────────────────────────────────────────

@faculty_required
def faculty_dashboard(request):
    """
    Placement dashboard for faculty.
    Displays analytics and lists placement drives.
    """
    drives = PlacementDrive.objects.all()
    applications = PlacementApplication.objects.select_related('drive', 'student').all()

    # Calculate statistics
    total_companies = PlacementDrive.objects.values('company_name').distinct().count()
    total_drives = drives.count()
    total_applied = applications.count()
    total_selected = applications.filter(status=PlacementApplication.STATUS_SELECTED).count()

    highest_package = PlacementDrive.objects.aggregate(max_pkg=Max('package'))['max_pkg'] or 0.00
    average_package = PlacementDrive.objects.aggregate(avg_pkg=Avg('package'))['avg_pkg'] or 0.00
    average_package = round(average_package, 2)

    total_students_count = Student.objects.count()
    unique_placed_count = PlacementApplication.objects.filter(
        status=PlacementApplication.STATUS_SELECTED
    ).values('student').distinct().count()
    
    placement_percentage = 0.00
    if total_students_count > 0:
        placement_percentage = round((unique_placed_count / total_students_count) * 100, 2)

    recent_applications = applications.order_by('-applied_at')[:8]

    return render(request, 'placements/faculty_dashboard.html', {
        'drives': drives,
        'recent_applications': recent_applications,
        'total_companies': total_companies,
        'total_drives': total_drives,
        'total_applied': total_applied,
        'total_selected': total_selected,
        'highest_package': highest_package,
        'average_package': average_package,
        'placement_percentage': placement_percentage,
    })


@faculty_required
def drive_create(request):
    """Create a new placement drive and notify eligible students."""
    form = PlacementDriveForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        drive = form.save()
        
        # Determine and notify eligible students
        students = Student.objects.all()
        notification_count = 0
        for student in students:
            student_cgpa = student.cgpa or Decimal('0.00')
            drive_min_cgpa = drive.min_cgpa or Decimal('0.00')
            student_backlogs = student.backlog_count or 0
            drive_max_backlogs = drive.max_backlogs or 0
            if student_cgpa >= drive_min_cgpa and student_backlogs <= drive_max_backlogs:
                PlacementNotification.objects.create(
                    student=student,
                    drive=drive,
                    message=f"New placement drive added: '{drive.company_name}' is recruiting for the '{drive.job_role}' role. package: {drive.package} LPA. Apply by {drive.application_deadline.strftime('%d-%b-%Y %I:%M %p')}!"
                )
                notification_count += 1

        messages.success(
            request, 
            f"Placement drive for {drive.company_name} created successfully. {notification_count} eligible students notified."
        )
        return redirect('placements:faculty_dashboard')
    
    return render(request, 'placements/drive_form.html', {
        'form': form,
        'title': 'Add Placement Drive'
    })


@faculty_required
def drive_update(request, pk):
    """Update an existing placement drive."""
    drive = get_object_or_404(PlacementDrive, pk=pk)
    form = PlacementDriveForm(request.POST or None, request.FILES or None, instance=drive)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"Placement drive for {drive.company_name} updated successfully.")
        return redirect('placements:faculty_dashboard')
    
    return render(request, 'placements/drive_form.html', {
        'form': form,
        'title': 'Edit Placement Drive',
        'drive': drive
    })


@faculty_required
def drive_delete(request, pk):
    """Delete a placement drive."""
    drive = get_object_or_404(PlacementDrive, pk=pk)
    if request.method == 'POST':
        company_name = drive.company_name
        drive.delete()
        messages.success(request, f"Placement drive for {company_name} deleted successfully.")
        return redirect('placements:faculty_dashboard')
    return render(request, 'placements/drive_confirm_delete.html', {'drive': drive})


@faculty_required
def update_application_status(request, pk):
    """Update student application status (selected, shortlisted, etc.)"""
    application = get_object_or_404(PlacementApplication, pk=pk)
    form = ApplicationStatusForm(request.POST or None, instance=application)
    if request.method == 'POST' and form.is_valid():
        app = form.save()
        # Notify student of their status change
        PlacementNotification.objects.create(
            student=app.student,
            drive=app.drive,
            message=f"Your application status for {app.drive.company_name} ({app.drive.job_role}) has been updated to '{app.status}'."
        )
        messages.success(request, f"Application status updated for {app.student.name}.")
        return redirect('placements:drive_detail', pk=app.drive.pk)
    
    return render(request, 'placements/application_status_form.html', {
        'form': form,
        'application': application
    })


# ─────────────────────────────────────────────────────────────
# Student Portal Views (RBAC: Student only)
# ─────────────────────────────────────────────────────────────

@student_required
def student_portal(request):
    """
    Placement portal for students.
    Allows students to browse jobs, filter by eligibility, and track application status.
    """
    student = get_object_or_404(Student, user=request.user)
    
    # Base drives query
    drives_qs = PlacementDrive.objects.all()

    # Search & Filters
    search_query = request.GET.get('q', '')
    pkg_filter = request.GET.get('package', '')
    status_filter = request.GET.get('status', '')
    eligibility_filter = request.GET.get('eligibility', '')  # 'eligible' or 'all'

    if search_query:
        drives_qs = drives_qs.filter(
            Q(company_name__icontains=search_query) | 
            Q(job_role__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    if pkg_filter:
        try:
            drives_qs = drives_qs.filter(package__gte=float(pkg_filter))
        except ValueError:
            pass

    if status_filter:
        drives_qs = drives_qs.filter(status=status_filter)

    # Compile drives with eligibility information
    drives_list = []
    student_cgpa = student.cgpa
    student_backlogs = student.backlog_count

    for drive in drives_qs:
        is_cgpa_eligible = student_cgpa >= drive.min_cgpa
        is_backlog_eligible = student_backlogs <= drive.max_backlogs
        is_eligible = is_cgpa_eligible and is_backlog_eligible

        # Filter out ineligible drives if filter is active
        if eligibility_filter == 'eligible' and not is_eligible:
            continue

        # Check if already applied
        applied_status = None
        app_qs = PlacementApplication.objects.filter(drive=drive, student=student)
        if app_qs.exists():
            applied_status = app_qs.first().status

        drives_list.append({
            'drive': drive,
            'is_cgpa_eligible': is_cgpa_eligible,
            'is_backlog_eligible': is_backlog_eligible,
            'is_eligible': is_eligible,
            'applied_status': applied_status
        })

    # Applied drives
    applied_opportunities = PlacementApplication.objects.filter(student=student).select_related('drive')

    # Unread notifications
    notifications = PlacementNotification.objects.filter(student=student, is_read=False)

    return render(request, 'placements/student_portal.html', {
        'drives_list': drives_list,
        'applied_opportunities': applied_opportunities,
        'notifications': notifications,
        'student': student,
        'q': search_query,
        'package': pkg_filter,
        'status': status_filter,
        'eligibility': eligibility_filter,
    })


@student_required
def apply_drive(request, drive_id):
    """Apply for a placement drive if eligible."""
    if request.method != 'POST':
        return HttpResponseForbidden("Method not allowed.")

    drive = get_object_or_404(PlacementDrive, pk=drive_id)
    student = get_object_or_404(Student, user=request.user)

    # 1. Check if already applied
    if PlacementApplication.objects.filter(drive=drive, student=student).exists():
        messages.warning(request, f"You have already applied for {drive.company_name}.")
        return redirect('placements:student_portal')

    # 2. Check if deadline passed
    if drive.is_deadline_passed:
        messages.error(request, f"Application deadline for {drive.company_name} has passed.")
        return redirect('placements:student_portal')

    # 3. Verify academic eligibility
    is_cgpa_eligible = student.cgpa >= drive.min_cgpa
    is_backlog_eligible = student.backlog_count <= drive.max_backlogs

    if not (is_cgpa_eligible and is_backlog_eligible):
        messages.error(request, f"You do not meet the academic eligibility criteria for {drive.company_name}.")
        return redirect('placements:student_portal')

    # 4. Create application
    try:
        PlacementApplication.objects.create(
            drive=drive,
            student=student,
            status=PlacementApplication.STATUS_APPLIED
        )
        messages.success(request, f"Successfully applied for {drive.company_name} - {drive.job_role} role.")
    except IntegrityError:
        messages.error(request, "Failed to submit application due to a database conflict.")

    return redirect('placements:student_portal')


@student_required
def mark_notification_as_read(request, pk):
    """Mark a notification as read."""
    student = get_object_or_404(Student, user=request.user)
    notification = get_object_or_404(PlacementNotification, pk=pk, student=student)
    notification.is_read = True
    notification.save()
    return redirect('placements:student_portal')


# ─────────────────────────────────────────────────────────────
# Shared Views (Faculty & Student)
# ─────────────────────────────────────────────────────────────

@login_required
def drive_detail(request, pk):
    """View details of a specific placement drive."""
    drive = get_object_or_404(PlacementDrive, pk=pk)
    
    # Determine user role
    is_faculty_user = request.user.is_superuser or request.user.groups.filter(name='Faculty').exists()
    
    if is_faculty_user:
        # Faculty sees list of applications and status forms
        applicants = PlacementApplication.objects.filter(drive=drive).select_related('student')
        return render(request, 'placements/drive_detail.html', {
            'drive': drive,
            'is_faculty_user': True,
            'applicants': applicants
        })
    else:
        # Student sees eligibility rules and application button
        student = get_object_or_404(Student, user=request.user)
        
        is_cgpa_eligible = student.cgpa >= drive.min_cgpa
        is_backlog_eligible = student.backlog_count <= drive.max_backlogs
        is_eligible = is_cgpa_eligible and is_backlog_eligible

        application = PlacementApplication.objects.filter(drive=drive, student=student).first()
        applied_status = application.status if application else None

        return render(request, 'placements/drive_detail.html', {
            'drive': drive,
            'is_faculty_user': False,
            'student': student,
            'is_eligible': is_eligible,
            'is_cgpa_eligible': is_cgpa_eligible,
            'is_backlog_eligible': is_backlog_eligible,
            'applied_status': applied_status
        })
