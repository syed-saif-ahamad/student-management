from django.contrib import admin
from django.utils.html import format_html
from .models import PlacementDrive, PlacementApplication, PlacementNotification


@admin.register(PlacementDrive)
class PlacementDriveAdmin(admin.ModelAdmin):
    list_display = [
        'company_name', 'job_role', 'package', 'location',
        'drive_date', 'application_deadline', 'status', 'applicant_count'
    ]
    list_filter = ['status', 'location', 'drive_date', 'created_at']
    search_fields = ['company_name', 'job_role', 'location']
    date_hierarchy = 'drive_date'
    ordering = ['-drive_date', '-created_at']
    
    readonly_fields = ['created_at', 'updated_at', 'applicant_count']
    
    fieldsets = (
        ('Company Information', {
            'fields': ('company_name', 'company_description', 'company_logo')
        }),
        ('Job Details', {
            'fields': ('job_role', 'package', 'location')
        }),
        ('Schedule', {
            'fields': ('application_deadline', 'drive_date', 'drive_time', 'status')
        }),
        ('Eligibility Criteria', {
            'fields': ('min_cgpa', 'max_backlogs')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'applicant_count'),
            'classes': ('collapse',)
        }),
    )
    
    def applicant_count(self, obj):
        count = obj.applications.count()
        if count > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">{}</span>',
                count
            )
        return '0'
    applicant_count.short_description = 'Applications'


@admin.register(PlacementApplication)
class PlacementApplicationAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'drive_company', 'drive_role', 'applied_at', 'status_badge'
    ]
    list_filter = ['status', 'applied_at', 'drive__company_name']
    search_fields = [
        'student__name', 'student__roll_number', 
        'drive__company_name', 'drive__job_role'
    ]
    date_hierarchy = 'applied_at'
    ordering = ['-applied_at']
    
    readonly_fields = ['applied_at']
    
    def drive_company(self, obj):
        return obj.drive.company_name
    drive_company.short_description = 'Company'
    
    def drive_role(self, obj):
        return obj.drive.job_role
    drive_role.short_description = 'Job Role'
    
    def status_badge(self, obj):
        colors = {
            'Applied': '#17a2b8',      # Info blue
            'Shortlisted': '#ffc107',  # Warning yellow
            'Interview Scheduled': '#fd7e14',  # Orange
            'Selected': '#28a745',     # Success green
            'Rejected': '#dc3545'      # Danger red
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 4px; font-size: 12px;">{}</span>',
            color, obj.status
        )
    status_badge.short_description = 'Status'


@admin.register(PlacementNotification)
class PlacementNotificationAdmin(admin.ModelAdmin):
    list_display = ['student', 'drive_company', 'message_preview', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at', 'drive__company_name']
    search_fields = ['student__name', 'drive__company_name', 'message']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    readonly_fields = ['created_at']
    
    def drive_company(self, obj):
        return obj.drive.company_name
    drive_company.short_description = 'Company'
    
    def message_preview(self, obj):
        return obj.message[:100] + '...' if len(obj.message) > 100 else obj.message
    message_preview.short_description = 'Message Preview'
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(
            request,
            f'{updated} notification(s) marked as read.'
        )
    mark_as_read.short_description = 'Mark selected notifications as read'
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(
            request,
            f'{updated} notification(s) marked as unread.'
        )
    mark_as_unread.short_description = 'Mark selected notifications as unread'