from django.contrib.auth.models import User
from django.db import models


class Student(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='student_profile',
    )
    roll_no = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    year = models.IntegerField()
    phone = models.CharField(max_length=15)
    joining_date = models.DateField()
    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.00,
        help_text="Student's Cumulative Grade Point Average (0.00 to 10.00)"
    )

    @property
    def backlog_count(self):
        from django.conf import settings
        from marks.models import Marks
        pass_threshold = getattr(settings, 'PASS_PERCENTAGE', 40)
        marks_qs = Marks.objects.filter(student=self)
        count = 0
        for rec in marks_qs:
            if rec.max_marks and (rec.marks / rec.max_marks * 100) < pass_threshold:
                count += 1
        return count

    class Meta:
        ordering = ['roll_no']

    def __str__(self):
        return f'{self.name} ({self.roll_no})'
