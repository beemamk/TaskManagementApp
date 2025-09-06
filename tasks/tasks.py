# from celery import shared_task

# @shared_task
# def print_five_times():
#     for i in range(1,5):
#         print('-----print-----', i)


from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from .models import Tasks  # Import your Task model (assuming it has fields like due_date, user, title)

@shared_task
def send_task_reminders():
    now = timezone.now().date()  # Get current date (use .datetime() if time-sensitive)
    due_tasks = Tasks.objects.filter(due_date=now, reminded=False)  # Query tasks due today, not yet reminded
    # Add filters like status='pending' if needed

    for task in due_tasks:
        user = task.user  # Assuming Task has a ForeignKey to User
        if user.email:  # Email from Google sign-in should be available
            subject = f'Reminder: Task "{task.title}" is due today'
            message = f'Hi {user.first_name},\n\nYour task "{task.title}" is due on {task.due_date}. Please check your app.\n\nThanks!'
            from_email = 'beemabmk@gmail.com'  # Verified SES sender
            recipient_list = [user.email]

            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=from_email,
                    recipient_list=recipient_list,
                    fail_silently=False,
                )
                task.reminded = True  # Mark as reminded (add a BooleanField to your Task model if not present)
                task.save()
                print(f"Reminder sent for task {task.id} to {user.email}")
            except Exception as e:
                print(f"Error sending reminder for task {task.id}: {e}")

