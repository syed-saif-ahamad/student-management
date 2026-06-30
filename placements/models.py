from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from students.models import Student


class PlacementDrive(models.Model):
    STATUS_UPCOMING = 'Upcoming'
    STATUS_ONGOING = 'Ongoing'
    STATUS_COMPLETED = 'Completed'

    STATUS_CHOICES = [
        (STATUS_UPCOMING, 'Upcoming'),
        (STATUS_ONGOING, 'Ongoing'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    company_name = models.CharField(max_length=100)
    company_description = models.TextField(blank=True)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    job_role = models.CharField(max_length=100)
    package = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Package in LPA (e.g. 12.50)"
    )
    location = models.CharField(max_length=100)
    application_deadline = models.DateTimeField()
    drive_date = models.DateField()
    drive_time = models.TimeField(null=True, blank=True, help_text="Time of the drive (e.g. 10:00 AM)")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UPCOMING
    )
    min_cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.00,
        help_text="Minimum CGPA required (0.00 to 10.00)"
    )
    max_backlogs = models.IntegerField(
        default=0,
        help_text="Maximum backlogs allowed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-drive_date', '-created_at']

    def __str__(self):
        return f'{self.company_name} - {self.job_role}'

    @property
    def is_deadline_passed(self):
        return timezone.now() > self.application_deadline


class PlacementApplication(models.Model):
    STATUS_APPLIED = 'Applied'
    STATUS_SHORTLISTED = 'Shortlisted'
    STATUS_INTERVIEW = 'Interview Scheduled'
    STATUS_SELECTED = 'Selected'
    STATUS_REJECTED = 'Rejected'

    STATUS_CHOICES = [
        (STATUS_APPLIED, 'Applied'),
        (STATUS_SHORTLISTED, 'Shortlisted'),
        (STATUS_INTERVIEW, 'Interview Scheduled'),
        (STATUS_SELECTED, 'Selected'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    drive = models.ForeignKey(
        PlacementDrive,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='placement_applications'
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_APPLIED
    )
    feedback = models.TextField(blank=True, help_text="Optional feedback from faculty/admin")

    class Meta:
        unique_together = ('drive', 'student')
        ordering = ['-applied_at']

    def __str__(self):
        return f'{self.student} applied for {self.drive}'


class PlacementNotification(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='placement_notifications'
    )
    drive = models.ForeignKey(
        PlacementDrive,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Notification for {self.student.name} - Drive: {self.drive.company_name}'
