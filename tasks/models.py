from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class Tasks(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title  = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    due_date = models.DateTimeField(null=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)