from django.urls import path
from . import views

app_name = 'placements'

urlpatterns = [
    path('dashboard/', views.faculty_dashboard, name='faculty_dashboard'),
    path('portal/', views.student_portal, name='student_portal'),
    path('drive/add/', views.drive_create, name='drive_create'),
    path('drive/<int:pk>/edit/', views.drive_update, name='drive_update'),
    path('drive/<int:pk>/delete/', views.drive_delete, name='drive_delete'),
    path('drive/<int:pk>/', views.drive_detail, name='drive_detail'),
    path('drive/<int:drive_id>/apply/', views.apply_drive, name='apply_drive'),
    path('application/<int:pk>/update/', views.update_application_status, name='update_application_status'),
    path('notification/<int:pk>/read/', views.mark_notification_as_read, name='mark_notification_as_read'),
]
