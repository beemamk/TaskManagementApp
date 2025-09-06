from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.conf import settings
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from django.http import JsonResponse

import requests
import urllib.parse
import secrets

from django.shortcuts import render
from .models import Tasks


from django.contrib.auth.decorators import login_required



@login_required
def task_list(request):
    print("request hit")
    user=request.user
    print(user)
    tasks = Tasks.objects.filter(user=request.user.id)
    for task in tasks:
        print(vars(task))
    # tasks = Tasks.objects.all()
    print(tasks, "=======tasks=========")
    return render(request, 'task-list.html',{'tasks':tasks})


def index(request):
    user = request.session.get('user')
    return render(request, 'login.html', {'user': user})


def google_login(request):
    try:
        # Generate a secure random state for CSRF protection
        state = secrets.token_urlsafe(32)
        request.session['google_state'] = state

        # Google OAuth2 authorization URL
        auth_url = 'https://accounts.google.com/o/oauth2/v2/auth'
        params = {
            'client_id': settings.GOOGLE_CLIENT_ID,
            'redirect_uri': settings.GOOGLE_REDIRECT_URI,
            'response_type': 'code',
            'scope': 'openid email profile',
            'state': state,
            'access_type': 'online',
            'prompt': 'select_account',
        }

        print('-----params----', params)
        auth_url = f"{auth_url}?{urllib.parse.urlencode(params)}"
        print('-----auth_url----', auth_url)
        # send_welcome_mail()
        # send_welcome_mail.delay()
        return redirect(auth_url)
    except AttributeError as e:
        print(f"Configuration error: {e}")
        return JsonResponse({'status': 'error', 'message': 'Server configuration error'}, status=500)



def google_callback(request):
    # Validate state parameter for CSRF protection
    state = request.GET.get('state')
    if state != request.session.get('google_state'):
        return JsonResponse({'status': 'error', 'message': 'Invalid state parameter'}, status=400)

    # Get the authorization code
    code = request.GET.get('code')
    if not code:
        return JsonResponse({'status': 'error', 'message': 'No code provided'}, status=400)

    # Exchange code for access token and ID token
    token_url = 'https://oauth2.googleapis.com/token'
    data = {
        'code': code,
        'client_id': settings.GOOGLE_CLIENT_ID,
        'client_secret': settings.GOOGLE_CLIENT_SECRET,
        'redirect_uri': settings.GOOGLE_REDIRECT_URI,
        'grant_type': 'authorization_code',
        'scope': 'openid email profile',  # Explicitly include scopes
    }

    try:
        response = requests.post(token_url, data=data)
        response.raise_for_status()
        token_data = response.json()

        # Debug: Log the token response
        print("Token endpoint response:", token_data)

        # Extract ID token
        id_token_str = token_data.get('id_token')
        if not id_token_str:
            return JsonResponse(
                {
                    'status': 'error',
                    'message': 'No ID token returned',
                    'token_response': token_data,  # Include response for debugging
                },
                status=400
            )

        # Verify the ID token
        id_info = id_token.verify_oauth2_token(
            id_token_str,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID
        )

        # Debug: Log the ID token info
        print("ID token info:", id_info)

        # Extract user information
        email = id_info.get('email')
        if not email:
            return JsonResponse({'status': 'error', 'message': 'Email not found in ID token'}, status=400)

        # Get or create user
        user, created = User.objects.get_or_create(
            email=email,
            defaults={'username': email.split('@')[0], 'password': state}
        )

        # Log in the user
        login(request, user)

        # Clear session state
        request.session.pop('google_state', None)

        # Redirect to the login page or another page
        return redirect('task_list')  # Adjust to your desired redirect URL
    except requests.exceptions.RequestException as e:
        print(f"Token exchange error: {e}")
        return JsonResponse({'status': 'error', 'message': f'Token exchange failed: {str(e)}'}, status=400)
    except ValueError as e:
        print(f"Token verification error: {e}")
        return JsonResponse({'status': 'error', 'message': f'Invalid token: {str(e)}'}, status=400)


from django.contrib.auth import logout
import logging

# Set up logging (if not already present)
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def logout_view(request):
    logger.debug(f"Logging out user: {request.user}")
    print('logged out========')
    logout(request)
    print('logged out')
    request.session.pop('user', None)
    request.session.pop('oauth_state', None)
    logger.debug("Session cleared and user logged out")
    return redirect('index')


def add_view(request):
    if request.method == 'POST':
        print('----request.method---------', request.POST)
        title = request.POST.get('title', None)
        description = request.POST.get('description', '')
        due_date = request.POST.get('due_date', '')
        Tasks.objects.create(user=request.user, title=title, description=description,due_date=due_date)
        return redirect('task_list')
    tasks = Tasks.objects.filter(user=request.user)
    return render(request, 'task_create.html', {'tasks': tasks})

def edit_view(request, pk):
    task = Tasks.objects.filter(id=pk, user=request.user).first()
    if not task:
        return redirect('task_list')

    if request.method == 'POST':
        task.title = request.POST.get('title', task.title)
        task.description = request.POST.get('description', task.description)
        task.due_date = request.POST.get('due_date', task.due_date)
        task.save()
        return redirect('task_list')

    return render(request, 'task_edit.html', {'task': task})


from django.shortcuts import redirect, get_object_or_404

@login_required
def delete_view(request, pk):
    task = get_object_or_404(Tasks, id=pk, user=request.user)
    
    if request.method == 'POST':
        # Check if the request is AJAX
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            task.delete()
            return JsonResponse({'success': True, 'message': 'Task deleted successfully'})
        # Fallback for non-AJAX POST (if needed)
        task.delete()
        return redirect('task_list')
    
    # For GET requests, redirect to task list (no separate confirmation page needed)
    return redirect('task_list')


from django.core.mail import send_mail

# Example function to send an email
def send_test_email():
    subject = 'Test Email from Django'
    message = 'This is a test email sent using AWS SES.'
    from_email = 'beemabmk@gmail.com'  # Must be verified in SES
    recipient_list = ['mariyambeevi1087@gmail.com']  # Must be verified if in sandbox mode

    try:
        result = send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        print(f"Email sent successfully: {result}")
    except Exception as e:
        print(f"Error sending email: {e}")