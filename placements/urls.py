from django.urls import path
from . import views

app_name = 'placements'

urlpatterns = [
    # Faculty Dashboard and Management
    path('', views.faculty_dashboard, name='faculty_dashboard'),
    path('drive/add/', views.drive_create, name='drive_create'),
    path('drive/<int:pk>/', views.drive_detail, name='drive_detail'),
    path('drive/<int:pk>/edit/', views.drive_update, name='drive_update'),
    path('drive/<int:pk>/delete/', views.drive_delete, name='drive_delete'),
    
    # Application Status Management (Faculty)
    path('application/<int:pk>/update-status/', views.update_application_status, name='update_application_status'),
    
    # Student Portal
    path('student-portal/', views.student_portal, name='student_portal'),
    path('apply/<int:drive_id>/', views.apply_drive, name='apply_drive'),
    
    # Notifications
    path('notification/<int:pk>/read/', views.mark_notification_as_read, name='mark_notification_read'),
]