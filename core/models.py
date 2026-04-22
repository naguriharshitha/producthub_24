from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    CATEGORY_CHOICES = [
        ('ADMIN', 'Admin'),
        ('SALES', 'Sales Representative'),
        ('PROCUREMENT', 'Procurement'),
        ('MANAGEMENT', 'Management'),
        ('FINANCE', 'Finance'),
    ]

    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    permission_by = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.username
class SalesCall(models.Model):
    user = models.ForeignKey('User', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Call {self.id} - {self.user.username}"


class SalesResponse(models.Model):
    call = models.ForeignKey(SalesCall, on_delete=models.CASCADE, related_name="responses")
    question = models.CharField(max_length=255)
    answer = models.TextField()

    def __str__(self):
        return self.question


class Quote(models.Model):
    call = models.OneToOneField(SalesCall, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)