import json
import os
import re
from decimal import Decimal
from django.conf import settings
from django.contrib.auth.models import User
from django.db.models import Q, Avg, Count
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from accounts.decorators import login_required
from students.models import Student
from attendance.models import Attendance
from marks.models import Marks
from fees.models import StudentFee


@login_required
def chatbot_view(request):
    return render(request, 'chatbot/chatbot.html')


def process_student_query(user_message, user):
    """Process queries related to student operations"""
    message_lower = user_message.lower()
    
    # ADD STUDENT
    if any(keyword in message_lower for keyword in ['add student', 'create student', 'new student', 'register student']):
        # Extract information using patterns
        name_match = re.search(r'name[:\s]+([a-zA-Z\s]+?)(?:,|roll|email|branch|phone|$)', user_message, re.IGNORECASE)
        roll_match = re.search(r'roll(?:\s+number)?[:\s]+([A-Z0-9]+)', user_message, re.IGNORECASE)
        email_match = re.search(r'email[:\s]+([\w\.-]+@[\w\.-]+)', user_message, re.IGNORECASE)
        phone_match = re.search(r'phone[:\s]+(\d{10})', user_message, re.IGNORECASE)
        branch_match = re.search(r'branch[:\s]+([a-zA-Z\s]+?)(?:,|$)', user_message, re.IGNORECASE)
        
        if name_match and roll_match:
            name = name_match.group(1).strip()
            roll_number = roll_match.group(1).strip()
            email = email_match.group(1).strip() if email_match else f"{roll_number.lower()}@student.edu"
            phone = phone_match.group(1) if phone_match else "0000000000"
            branch = branch_match.group(1).strip() if branch_match else "General"
            
            try:
                # Create user account
                username = roll_number.lower()
                if User.objects.filter(username=username).exists():
                    return f"❌ Student with roll number {roll_number} already exists!"
                
                user_obj = User.objects.create_user(
                    username=username,
                    email=email,
                    password='student123'  # Default password
                )
                
                # Create student
                student = Student.objects.create(
                    user=user_obj,
                    name=name,
                    roll_number=roll_number,
                    email=email,
                    phone=phone,
                    branch=branch,
                    section='A',
                    cgpa=Decimal('0.00')
                )
                
                return f"✅ **Student Added Successfully!**\n\n**Name:** {name}\n**Roll Number:** {roll_number}\n**Email:** {email}\n**Branch:** {branch}\n**Default Password:** student123\n\nThe student can now log in with roll number as username."
            except Exception as e:
                return f"❌ Error adding student: {str(e)}"
        else:
            return "❌ Please provide student details in this format:\n\nAdd student name: John Doe, roll: CS101, email: john@example.com, phone: 9876543210, branch: Computer Science"
    
    # SEARCH/FIND STUDENT
    elif any(keyword in message_lower for keyword in ['find student', 'search student', 'get student', 'show student', 'student details']):
        # Extract search term
        search_match = re.search(r'(?:find|search|get|show)\s+student\s+(.+)', message_lower)
        if search_match:
            search_term = search_match.group(1).strip()
            
            students = Student.objects.filter(
                Q(name__icontains=search_term) |
                Q(roll_number__icontains=search_term) |
                Q(email__icontains=search_term) |
                Q(branch__icontains=search_term)
            )[:5]
            
            if students.exists():
                result = "📋 **Found Students:**\n\n"
                for student in students:
                    result += f"**{student.name}**\n"
                    result += f"Roll: {student.roll_number}\n"
                    result += f"Branch: {student.branch} | Section: {student.section}\n"
                    result += f"CGPA: {student.cgpa}\n"
                    result += f"Email: {student.email}\n"
                    result += f"Phone: {student.phone}\n\n"
                return result
            else:
                return f"❌ No students found matching '{search_term}'"
        else:
            return "Please specify search term. Example: 'find student John' or 'search student CS101'"
    
    # LIST ALL STUDENTS
    elif any(keyword in message_lower for keyword in ['list students', 'all students', 'show all students', 'get all students']):
        students = Student.objects.all()[:10]
        
        if students.exists():
            result = f"📋 **Student List** (Showing {students.count()} students):\n\n"
            for student in students:
                result += f"• **{student.name}** ({student.roll_number}) - {student.branch} - CGPA: {student.cgpa}\n"
            
            total = Student.objects.count()
            if total > 10:
                result += f"\n_(Showing first 10 of {total} total students)_"
            return result
        else:
            return "❌ No students found in the system."
    
    # STUDENT STATISTICS
    elif any(keyword in message_lower for keyword in ['student stats', 'student statistics', 'how many students', 'total students']):
        total = Student.objects.count()
        avg_cgpa = Student.objects.aggregate(avg=Avg('cgpa'))['avg'] or 0
        branches = Student.objects.values('branch').annotate(count=Count('id'))
        
        result = f"📊 **Student Statistics:**\n\n"
        result += f"**Total Students:** {total}\n"
        result += f"**Average CGPA:** {avg_cgpa:.2f}\n\n"
        result += f"**Branch-wise Count:**\n"
        for branch in branches:
            result += f"• {branch['branch']}: {branch['count']} students\n"
        
        return result
    
    # ATTENDANCE
    elif any(keyword in message_lower for keyword in ['attendance', 'present', 'absent']):
        roll_match = re.search(r'(?:of|for)\s+([A-Z0-9]+)', user_message, re.IGNORECASE)
        if roll_match:
            roll_number = roll_match.group(1)
            try:
                student = Student.objects.get(roll_number__iexact=roll_number)
                attendance_records = Attendance.objects.filter(student=student).order_by('-date')[:5]
                
                if attendance_records.exists():
                    total = Attendance.objects.filter(student=student).count()
                    present = Attendance.objects.filter(student=student, status='Present').count()
                    percentage = (present / total * 100) if total > 0 else 0
                    
                    result = f"📅 **Attendance for {student.name}** ({roll_number}):\n\n"
                    result += f"**Overall:** {present}/{total} days ({percentage:.1f}%)\n\n"
                    result += "**Recent Records:**\n"
                    for att in attendance_records[:5]:
                        status_emoji = "✅" if att.status == "Present" else "❌"
                        result += f"{status_emoji} {att.date.strftime('%d %b %Y')} - {att.status}\n"
                    return result
                else:
                    return f"No attendance records found for {student.name} ({roll_number})"
            except Student.DoesNotExist:
                return f"❌ Student with roll number {roll_number} not found."
        else:
            return "Please specify roll number. Example: 'attendance of CS101'"
    
    # MARKS/GRADES
    elif any(keyword in message_lower for keyword in ['marks', 'grades', 'scores', 'results']):
        roll_match = re.search(r'(?:of|for)\s+([A-Z0-9]+)', user_message, re.IGNORECASE)
        if roll_match:
            roll_number = roll_match.group(1)
            try:
                student = Student.objects.get(roll_number__iexact=roll_number)
                marks = Marks.objects.filter(student=student).order_by('-exam_date')[:5]
                
                if marks.exists():
                    result = f"📝 **Marks for {student.name}** ({roll_number}):\n\n"
                    for mark in marks:
                        result += f"**{mark.subject}** ({mark.exam_type})\n"
                        result += f"Marks: {mark.marks}/{mark.max_marks} ({mark.percentage}%)\n"
                        result += f"Date: {mark.exam_date.strftime('%d %b %Y')}\n\n"
                    return result
                else:
                    return f"No marks records found for {student.name} ({roll_number})"
            except Student.DoesNotExist:
                return f"❌ Student with roll number {roll_number} not found."
        else:
            return "Please specify roll number. Example: 'marks of CS101'"
    
    return None  # No student query detected


@csrf_exempt
def chat_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method allowed'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)
        
        # First try to process as a student query
        student_response = process_student_query(user_message, request.user)
        
        if student_response:
            return JsonResponse({'response': student_response})
        
        # If not a student query, use AI (if configured)
        api_key = os.getenv('GEMINI_API_KEY') or getattr(settings, 'GEMINI_API_KEY', '')
        
        if not api_key:
            # Provide help without AI
            help_text = """
🤖 **AI Assistant - Student Management System**

I can help you with:

**Student Operations:**
• Add student: "Add student name: John Doe, roll: CS101, email: john@edu.com, branch: Computer Science"
• Find student: "Find student CS101" or "Search student John"
• List students: "List all students" or "Show all students"
• Student stats: "Show student statistics"

**Attendance:**
• Check attendance: "Attendance of CS101"

**Marks:**
• View marks: "Marks of CS101" or "Grades of CS101"

**Examples:**
- "Add student name: Alice Smith, roll: CS102, email: alice@edu.com, phone: 9876543210, branch: Computer Science"
- "Find student CS101"
- "List all students"
- "Attendance of CS101"
- "Show student statistics"

_Note: AI responses are disabled. Configure GEMINI_API_KEY in .env for AI-powered responses._
            """
            return JsonResponse({'response': help_text.strip()})
        
        # Use AI for general queries with new API
        try:
            import google.generativeai as genai
            
            # Configure with API key
            genai.configure(api_key=api_key)
            
            # Use the latest stable model - gemini-pro (not gemini-1.5-flash which requires v1 API)
            model = genai.GenerativeModel('gemini-pro')
            
            context = (
                "You are an AI assistant for a Student Management System. "
                "Help users with questions about students, attendance, marks, fees, placements, and general academic queries. "
                "Be helpful, concise, and professional. "
            )
            
            full_prompt = f"{context}\n\nUser question: {user_message}"
            response = model.generate_content(full_prompt)
            
            if response.text:
                return JsonResponse({'response': response.text})
            else:
                return JsonResponse({'response': 'I apologize, but I could not generate a response. Please try rephrasing your question.'})
                
        except Exception as e:
            error_msg = str(e)
            
            # Handle specific errors
            if '404' in error_msg or 'not found' in error_msg.lower():
                return JsonResponse({
                    'response': '❌ **AI Model Error**\n\nThe AI service is currently unavailable. However, you can still use student operation commands like:\n\n• "List all students"\n• "Find student <roll_number>"\n• "Show student statistics"'
                })
            elif 'API_KEY_INVALID' in error_msg or 'invalid' in error_msg.lower():
                return JsonResponse({
                    'response': '🔑 **Invalid API Key**\n\nThe GEMINI_API_KEY appears to be invalid. You can still use student operations without AI.'
                })
            else:
                return JsonResponse({
                    'response': f'⚠️ **Error:** {error_msg}\n\nYou can still use student operation commands.'
                })
            
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON format'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'An error occurred: {str(e)}'}, status=500)
