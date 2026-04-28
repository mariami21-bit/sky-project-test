from django.contrib import admin
from .models import Department, Team, TeamDependency, Report, Profile #,Message

# I am registering all shared models so they appear in the Django admin dashboard
admin.site.register(Department)
admin.site.register(Team)
admin.site.register(TeamDependency)
#admin.site.register(Message)
admin.site.register(Report)
admin.site.register(Profile)