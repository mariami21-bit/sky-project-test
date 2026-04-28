import sqlite3
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sky_project.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Department, Team, TeamDependency, Message, Report
from schedule.models import Meeting, MeetingAttendance

# Connect to the old database
old_db = sqlite3.connect('New_Database')
cursor = old_db.cursor()

# Import Departments
print("Importing departments...")
cursor.execute("SELECT department_id, department_name, specialisation, department_head FROM Department")
for dept in cursor.fetchall():
    Department.objects.get_or_create(
        id=dept[0],
        defaults={
            'department_name': dept[1].strip() if dept[1] else '',
            'specialisation': dept[2] or '',
        }
    )
    print(f"  Added: {dept[1]}")

# Import Users
print("Importing users...")
cursor.execute("SELECT user_id, username, password, name, email FROM User")
for u in cursor.fetchall():
    if not User.objects.filter(username=u[1]).exists():
        user = User.objects.create_user(
            username=u[1],
            password=u[2],
            email=u[3] or '',
        )
        name_parts = (u[3] or '').split(' ')
        user.first_name = name_parts[0] if len(name_parts) > 0 else ''
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''
        user.save()
        print(f"  Added: {u[1]}")

# Import Teams
print("Importing teams...")
cursor.execute("SELECT team_id, team_name, description, code_repository, Slack_channel, team_type, jira_project_name, jira_board_link, workstream, development_focus_area, skills_technologies, department_id, team_leader FROM Team")
for team in cursor.fetchall():
    dept = Department.objects.filter(id=team[11]).first()
    leader = User.objects.filter(id=team[12]).first()
    Team.objects.get_or_create(
        id=team[0],
        defaults={
            'team_name': team[1] or '',
            'description': team[2] or '',
            'code_repository': team[3] or '',
            'slack_channel': team[4] or '',
            'team_type': team[5] or '',
            'jira_project_name': team[6] or '',
            'jira_board_link': team[7] or '',
            'workstream': team[8] or '',
            'development_focus_area': team[9] or '',
            'skills_technologies': team[10] or '',
            'department': dept,
            'team_leader': leader,
        }
    )
    print(f"  Added: {team[1]}")

# Import Messages
print("Importing messages...")
cursor.execute("SELECT message_id, subject, body, status, sent_at, sender_ID, receiver_ID FROM Message")
for msg in cursor.fetchall():
    sender = User.objects.filter(id=msg[5]).first()
    receiver = User.objects.filter(id=msg[6]).first()
    if sender and receiver:
        Message.objects.get_or_create(
            id=msg[0],
            defaults={
                'subject': msg[1] or '',
                'body': msg[2] or '',
                'status': 'sent',
                'sender': sender,
                'receiver': receiver,
            }
        )
        print(f"  Added: {msg[1]}")

# Import Meetings
print("Importing meetings...")
cursor.execute("SELECT meeting_id, date, time, platform, recurrence_type, Subject, Comments FROM Meetings")
for m in cursor.fetchall():
    Meeting.objects.get_or_create(
        meeting_id=m[0],
        defaults={
            'date': m[1],
            'time': m[2],
            'platform': m[3] or '',
            'recurrence_type': m[4] or '',
            'subject': m[5] or '',
            'comments': m[6] or '',
        }
    )
    print(f"  Added meeting: {m[5]}")

# Import Team Dependencies
print("Importing dependencies...")
cursor.execute("SELECT dependency_id, description, dependency_type, team_id, depends_on_team_id FROM TeamDependency")
for dep in cursor.fetchall():
    team = Team.objects.filter(id=dep[3]).first()
    depends_on = Team.objects.filter(id=dep[4]).first()
    if team and depends_on:
        TeamDependency.objects.get_or_create(
            id=dep[0],
            defaults={
                'description': dep[1] or '',
                'dependency_type': 'upstream',
                'team': team,
                'depends_on_team': depends_on,
            }
        )
        print(f"  Added dependency")

# Import Meeting Attendance
print("Importing meeting attendance...")
cursor.execute("SELECT attendance_id, meeting_id, user_id FROM MeetingAttendance")
for att in cursor.fetchall():
    meeting = Meeting.objects.filter(meeting_id=att[1]).first()
    user = User.objects.filter(id=att[2]).first()
    if meeting and user:
        MeetingAttendance.objects.get_or_create(
            id=att[0],
            defaults={
                'meeting': meeting,
                'user': user,
            }
        )
        print(f"  Added attendance for: {user.username}")

# Import Reports
print("Importing reports...")
cursor.execute("SELECT report_id, reportType, generatedAt, user_id FROM Report")
for rep in cursor.fetchall():
    user = User.objects.filter(id=rep[3]).first()
    if user:
        Report.objects.get_or_create(
            id=rep[0],
            defaults={
                'report_type': rep[1] or '',
                'user': user,
            }
        )
        print(f"  Added report: {rep[1]}")

# Import Profiles - linking users to teams
# Based on django4 lecture, slide 5 - "Extend User Model"
print("Importing profiles...")
cursor.execute("SELECT user_id, username, team_id, daily_standup FROM User")
for u in cursor.fetchall():
    user = User.objects.filter(username=u[1]).first()
    team = Team.objects.filter(id=u[2]).first()
    if user:
        from core.models import Profile
        Profile.objects.get_or_create(
            user=user,
            defaults={
                'team': team,
                'daily_standup': u[3] or '',
            }
        )
        print(f"  Added profile for: {u[1]}")

old_db.close()
print("All done!")