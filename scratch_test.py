import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sms_project.settings')
django.setup()

from django.contrib.auth.models import User

print("Checking users in database...")
for u in User.objects.all():
    groups = [g.name for g in u.groups.all()]
    is_faculty = u.groups.filter(name='Faculty').exists() or u.is_superuser
    print(f"User: {u.username}, Email: {u.email}, Superuser: {u.is_superuser}, Groups: {groups}, IsFaculty: {is_faculty}")
