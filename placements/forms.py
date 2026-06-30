from django import forms
from django.core.exceptions import ValidationError
from .models import PlacementDrive, PlacementApplication


class PlacementDriveForm(forms.ModelForm):
    class Meta:
        model = PlacementDrive
        fields = [
            'company_name', 'company_description', 'company_logo',
            'job_role', 'package', 'location',
            'application_deadline', 'drive_date', 'drive_time', 'status',
            'min_cgpa', 'max_backlogs'
        ]
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Google India'}),
            'company_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Job description and requirements...'}),
            'company_logo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'job_role': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Software Development Engineer'}),
            'package': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.00', 'placeholder': 'CTC in LPA (e.g. 12.50)'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Bangalore, India'}),
            'application_deadline': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'drive_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'drive_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'min_cgpa': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.00', 'max': '10.00', 'placeholder': 'Minimum CGPA required'}),
            'max_backlogs': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'Maximum backlogs allowed'}),
        }

    def clean_min_cgpa(self):
        min_cgpa = self.cleaned_data.get('min_cgpa')
        if min_cgpa is not None and (min_cgpa < 0 or min_cgpa > 10):
            raise ValidationError("Minimum CGPA must be between 0.00 and 10.00")
        return min_cgpa

    def clean(self):
        cleaned_data = super().clean()
        deadline = cleaned_data.get('application_deadline')
        drive_date = cleaned_data.get('drive_date')
        
        if deadline and drive_date:
            if deadline.date() > drive_date:
                raise ValidationError("Application deadline must be on or before the drive date.")
        return cleaned_data


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = PlacementApplication
        fields = ['status', 'feedback']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add interview feedback or notes...'}),
        }
