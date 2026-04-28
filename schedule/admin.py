from django.contrib import admin
from .models import Meeting, MeetingAttendance

admin.site.register(Meeting)
admin.site.register(MeetingAttendance)