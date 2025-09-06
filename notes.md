EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'email-smtp.ap-south-1.amazonaws.com'  # Replace REGION with your AWS region
EMAIL_PORT = 587  # Or 465 for SSL/TLS
EMAIL_HOST_USER = 'AKIAVUZNILB36XRK2COH'
EMAIL_HOST_PASSWORD = 'BNMUx8H8Gw6Xo5kB387HOuz+3sGymYQiyDKyvRJeGFZc'
EMAIL_USE_TLS = True  # Or EMAIL_USE_SSL = True for port 465


from django.core.mail import send_mail
from django.conf import settings

send_mail( 'Test Email', 'he.lo im from bee,a .com', 'beemabmk@gmail.com', ['aasaru198@gmail.com'], fail_silently=False, )


AM user name

ses-smtp-user.20250901-222009
SMTP user name

AKIAVUZNILB36XRK2COH
SMTP password

BNMUx8H8Gw6Xo5kB387HOuz+3sGymYQiyDKyvRJeGFZc