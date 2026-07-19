import json
import os
import google.generativeai as genai
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from accounts.decorators import login_required


@login_required
def chatbot_view(request):
    return render(request, 'chatbot/chatbot.html')


@csrf_exempt
def chat_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method allowed'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        # Get API key from settings or environment
        api_key = getattr(settings, 'GEMINI_API_KEY', '') or os.getenv('GEMINI_API_KEY')
        
        if not api_key:
            return JsonResponse({
                'response': '⚠️ **API Key Missing!**\n\nPlease configure GEMINI_API_KEY in your .env file or settings.py'
            })

        # Configure Gemini API
        genai.configure(api_key=api_key)
        
        # Use the correct model name - gemini-1.5-flash is available
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Generate response with context about the student management system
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
            return JsonResponse({'error': 'No response generated from the AI model'}, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON format'}, status=400)
    except Exception as e:
        error_msg = str(e)
        
        # Handle specific Gemini API errors
        if '404' in error_msg and 'models/gemini' in error_msg:
            return JsonResponse({
                'response': '❌ **Model Error!**\n\nThe Gemini model is not accessible. Please check your API key permissions or try again later.'
            })
        elif 'API_KEY_INVALID' in error_msg or 'invalid API key' in error_msg.lower():
            return JsonResponse({
                'response': '🔑 **Invalid API Key!**\n\nPlease check your GEMINI_API_KEY in the .env file.'
            })
        else:
            return JsonResponse({'error': f'An error occurred: {error_msg}'}, status=500)
