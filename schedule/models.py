from django.db import models
from django.contrib.auth.models import User


class Meeting(models.Model):
    
    PLATFORM_CHOICES = [
        ('Microsoft Teams', 'Microsoft Teams'),
        ('Slack', 'Slack'),
        ('Zoom', 'Zoom'),
        ('Google Meet', 'Google Meet'),
        ('Skype', 'Skype'),
    ]

    RECURRENCE_CHOICES = [
        ('None', 'None'),
        ('Weekly', 'Weekly'),
        ('Monthly', 'Monthly'),
    ]

    meeting_id = models.AutoField(primary_key=True)
    date = models.DateField()
    time = models.TimeField()
    platform = models.CharField(max_length=100, choices=PLATFORM_CHOICES)
    recurrence_type = models.CharField(max_length=20, choices=RECURRENCE_CHOICES)
    subject = models.CharField(max_length=200)
    comments = models.TextField(blank=True)
    # Tracking which user created the meeting - needed for edit/delete permissions
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='created_meetings')

    def __str__(self):
        return self.subject


class MeetingAttendance(models.Model):
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.meeting.subject} - {self.user.username}"