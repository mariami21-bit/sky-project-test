from django.db import models
from django.contrib.auth.models import User


class Department(models.Model):
    department_name = models.CharField(max_length=200)
    specialisation = models.TextField(blank=True)
    department_head = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.department_name


class Team(models.Model):
    team_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    code_repository = models.URLField(blank=True)
    slack_channel = models.CharField(max_length=200, blank=True)
    team_type = models.CharField(max_length=100, blank=True)
    jira_project_name = models.CharField(max_length=200, blank=True)
    jira_board_link = models.URLField(blank=True)
    workstream = models.CharField(max_length=200, blank=True)
    development_focus_area = models.TextField(blank=True)
    skills_technologies = models.TextField(blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    team_leader = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):  
        return self.team_name


class TeamDependency(models.Model):
    DEPENDENCY_TYPES = [
        ('upstream', 'Upstream'),
        ('downstream', 'Downstream'),
    ]
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='dependencies')
    depends_on_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='dependents')
    dependency_type = models.CharField(max_length=20, choices=DEPENDENCY_TYPES)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.team.team_name} -> {self.depends_on_team.team_name}"


class Message(models.Model):
    STATUS_CHOICES = [
        ('sent', 'Sent'),
        ('draft', 'Draft'),
    ]
    subject = models.CharField(max_length=200)
    body = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='sent')
    sent_at = models.DateTimeField(auto_now_add=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')

    def __str__(self):
        return self.subject


class Report(models.Model):
    report_type = models.CharField(max_length=200)
    generated_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.report_type
    
    
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)
    daily_standup = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.user.username    