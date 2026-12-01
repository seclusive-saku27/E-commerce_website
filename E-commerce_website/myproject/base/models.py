from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

# Custom User model
class Profile(AbstractUser):
    groups = models.ManyToManyField(
        Group,
        blank=True,
        related_name='profile_groups',
        related_query_name='profile'
    )
    user_permissions = models.ManyToManyField(
        Permission,
        blank=True,
        related_name='profile_user_permissions',
        related_query_name='profile'
    )

    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('manager', 'Manager'),
        ('sales', 'Sales Representative'),
        ('support', 'Support Staff'),
        ('employee', 'Employee'),
    ]

    DEPARTMENT_CHOICES = [
        ('sales', 'Sales'),
        ('marketing', 'Marketing'),
        ('support', 'Customer Support'),
        ('development', 'Product Development'),
        ('operations', 'Operations'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    department = models.CharField(max_length=20, choices=DEPARTMENT_CHOICES, blank=True, null=True)
    bio = models.TextField(blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    hire_date = models.DateField(default=timezone.now)
    last_activity = models.DateTimeField(auto_now=True)
    linkedin = models.URLField(blank=True, null=True)
    twitter = models.URLField(blank=True, null=True)

    class Meta:
        ordering = ['-date_joined']
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'

    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"


# Client model
class Client(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('lead', 'Lead'),
        ('prospect', 'Prospect'),
        ('lost', 'Lost'),
    ]

    INDUSTRY_CHOICES = [
        ('technology', 'Technology'),
        ('finance', 'Finance'),
        ('healthcare', 'Healthcare'),
        ('education', 'Education'),
        ('retail', 'Retail'),
        ('manufacturing', 'Manufacturing'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    company = models.CharField(max_length=100)
    industry = models.CharField(max_length=50, choices=INDUSTRY_CHOICES, default='other')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='lead')
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=50, blank=True, null=True)
    country = models.CharField(max_length=50, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    website = models.URLField(blank=True, null=True)

    annual_revenue = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    profit = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    loss = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)

    assigned_to = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_clients')
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, related_name='created_clients')

    deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    client_notes = models.TextField(blank=True, null=True)
    key_contacts = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['company']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.company})"


class ClientHistory(models.Model):
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('status_changed', 'Status Changed'),
        ('assigned', 'Assigned'),
        ('note_added', 'Note Added'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='history_records')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    changed_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    old_values = models.JSONField(blank=True, null=True)
    new_values = models.JSONField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-changed_at']


class Interaction(models.Model):
    INTERACTION_TYPE_CHOICES = [
        ('call', 'Phone Call'),
        ('email', 'Email'),
        ('meeting', 'Meeting'),
        ('demo', 'Product Demo'),
        ('support', 'Support Ticket'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='interactions')
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPE_CHOICES)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField(default=timezone.now)
    duration = models.PositiveIntegerField(blank=True, null=True)
    initiated_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, related_name='initiated_interactions')
    participants = models.ManyToManyField(Profile, blank=True, related_name='participated_interactions')
    follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(blank=True, null=True)
    follow_up_notes = models.TextField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.get_interaction_type_display()} with {self.client}"


class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]

    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    assigned_to = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='tasks')
    assigned_by = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='assigned_tasks')
    deadline = models.DateField()
    completed_on = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    is_deleted = models.BooleanField(default=False)
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True, related_name='client_tasks')
    interaction = models.ForeignKey(Interaction, on_delete=models.SET_NULL, null=True, blank=True, related_name='task_interactions')
    progress = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])

    class Meta:
        ordering = ['-priority', 'deadline']


class Deal(models.Model):
    STAGE_CHOICES = [
        ('prospecting', 'Prospecting'),
        ('qualification', 'Qualification'),
        ('proposal', 'Proposal'),
        ('negotiation', 'Negotiation'),
        ('closed_won', 'Closed Won'),
        ('closed_lost', 'Closed Lost'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='deals')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expected_close_date = models.DateField()
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='prospecting')
    probability = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    owner = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, related_name='owned_deals')
    team = models.ManyToManyField(Profile, blank=True, related_name='team_deals')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    is_closed = models.BooleanField(default=False)
    is_won = models.BooleanField(default=False)
    related_tasks = models.ManyToManyField(Task, blank=True, related_name='deal_tasks')
    related_interactions = models.ManyToManyField(Interaction, blank=True, related_name='deal_interactions')

    class Meta:
        ordering = ['-expected_close_date']


class Document(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('contract', 'Contract'),
        ('proposal', 'Proposal'),
        ('invoice', 'Invoice'),
        ('report', 'Report'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to='documents/')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPE_CHOICES, default='other')
    uploaded_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, blank=True, null=True, related_name='client_documents')
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, blank=True, null=True, related_name='deal_documents')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, blank=True, null=True, related_name='task_documents')
    is_private = models.BooleanField(default=False)
    shared_with = models.ManyToManyField(Profile, blank=True, related_name='shared_documents')

    class Meta:
        ordering = ['-uploaded_at']


class Note(models.Model):
    content = models.TextField()
    author = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, blank=True, null=True, related_name='client_notes')
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, blank=True, null=True, related_name='deal_notes')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, blank=True, null=True, related_name='task_notes')
    is_private = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']


class Notification(models.Model):
    recipient = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.URLField(blank=True, null=True)
    related_client = models.ForeignKey(Client, on_delete=models.SET_NULL, blank=True, null=True)
    related_task = models.ForeignKey(Task, on_delete=models.SET_NULL, blank=True, null=True)
    related_deal = models.ForeignKey(Deal, on_delete=models.SET_NULL, blank=True, null=True)

    class Meta:
        ordering = ['-created_at']


class PrivateMessage(models.Model):
    sender = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='received_messages')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    parent_message = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True)

    class Meta:
        ordering = ['-timestamp']


class Team(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    members = models.ManyToManyField(Profile, related_name='teams')
    leader = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, related_name='led_teams')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']


class Report(models.Model):
    REPORT_TYPE_CHOICES = [
        ('sales', 'Sales'),
        ('activity', 'Activity'),
        ('performance', 'Performance'),
        ('custom', 'Custom'),
    ]

    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    data = models.JSONField()
    is_scheduled = models.BooleanField(default=False)
    schedule_frequency = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        choices=[('daily', 'Daily'), ('weekly', 'Weekly'), ('monthly', 'Monthly')]
    )
    recipients = models.ManyToManyField(Profile, blank=True, related_name='reports')

    class Meta:
        ordering = ['-created_at']
