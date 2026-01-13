
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):
    ROLE_CHOICES = (
        ('CONSULTANT', 'Consultant'),
        ('KNOWLEDGE_CHAMPION', 'Knowledge Champion'),
        ('COMPLIANCE_OFFICER', 'Compliance Officer'),
        ('SYSTEM_ADMIN', 'System Admin'),
    )
    username = None
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CONSULTANT')
    points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    region = models.CharField(max_length=50, default='EMEA')
    badges = models.JSONField(default=list, blank=True)

    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def save(self, *args, **kwargs):
        self.level = (self.points // 100) + 1
        super().save(*args, **kwargs)

class Project(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    region = models.CharField(max_length=50)
    def __str__(self): return self.code

class Asset(models.Model):
    STATUS_CHOICES = (
        ('DRAFT', 'Draft'), ('PENDING', 'Pending'), ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'), ('CANONICAL', 'Canonical'),
    )
    title = models.CharField(max_length=255)
    category = models.CharField(max_length=100) # Simplified to string
    industry = models.CharField(max_length=100)
    region = models.CharField(max_length=50)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assets')
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    tags = models.JSONField(default=list)
    views = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Comment(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='comments_rel')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
