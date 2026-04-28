from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .forms import MeetingForm
from .models import Meeting, MeetingAttendance
import json
import datetime


@login_required
def schedule_page(request):
    # Checking if the form was submitted
    if request.method == 'POST':
        # Build the Meeting form using the submitted data
        form = MeetingForm(request.POST)

        # Only continue if the Meeting form is valid
        if form.is_valid():
            # Save the meeting and set the creator to the logged-in user
            meeting = form.save(commit=False)
            meeting.created_by = request.user
            meeting.save()

            # Read the Participants text box from the template
            participant_usernames = request.POST.getlist('participants')

            # Loop through each typed username
            for username in participant_usernames:
                try:
                    # Find a Django user whose username matches this text
                    # __iexact makes the match case-insensitive
                    user = User.objects.get(username__iexact=username)

                    # Create one MeetingAttendance record linking the saved meeting to the found user
                    MeetingAttendance.objects.create(meeting=meeting, user=user)

                except User.DoesNotExist:
                    # If the username does not exist, skip it for now
                    pass

            # Redirect only AFTER both the meeting and attendance are handled
            return redirect('schedule')

    else:
        # If the page is opened normally, show an empty form
        form = MeetingForm()

    # Getting all meetings from the database to display on the page. Also I am making sure it uses "today's date" so it can show meetings from today onwards.
    meetings = Meeting.objects.filter(date__gte=datetime.date.today()).order_by('date', 'time') 

    all_users = User.objects.all().order_by('first_name')

    # I build a list of meeting data for the CalendarJS calendar PP-Week 9
    meeting_data = []
    for m in meetings:
        # I calculate an end time 1 hour after the start
        start_datetime = datetime.datetime.combine(m.date, m.time)
        end_datetime = start_datetime + datetime.timedelta(hours=1)

        meeting_data.append({
            'guid': str(m.meeting_id),
            'title': m.subject,
            'date': m.date.strftime('%Y-%m-%d'),
            'start': m.time.strftime('%H:%M'),
            'end': end_datetime.strftime('%H:%M'),
        })
    meeting_data_json = json.dumps(meeting_data)

    # I read the view type from the URL, default is week (Week 5 slides - search function)
    view_type = request.GET.get('view', 'week')
    if view_type == 'today':
        view_type = 'day'

    # I calculate the week start dates for the month view
    import datetime as dt
    today = dt.date.today()
    # I find the start of the current week (Monday)
    start_of_week = today - dt.timedelta(days=today.weekday())

    # I create dates for the remaining weeks of the month
    month_weeks = []
    current = start_of_week
    while len(month_weeks) < 4:
        month_weeks.append(current.strftime('%Y-%m-%d'))
        current += dt.timedelta(days=7)

    # Send the form and meetings to the template
    return render(request, 'schedule/schedule.html', {
        'form': form,
        'meetings': meetings,
        'all_users': all_users,
        'meeting_data_json': meeting_data_json,
        'view_type': view_type,
        'month_weeks': json.dumps(month_weeks),
    })


# Edit meeting view (adapted from Week 8, Slide 28)
@login_required
def edit_meeting(request, meeting_id):
    meeting = get_object_or_404(Meeting, meeting_id=meeting_id)

    # Only the creator or an admin can edit (Week 8, Slide 28 )
    if request.user != meeting.created_by and not request.user.is_staff:
        return redirect('schedule')

    if request.method == 'POST':
        form = MeetingForm(request.POST, instance=meeting)
        if form.is_valid():
            form.save()
            # Remove old participants and save new ones
            meeting.meetingattendance_set.all().delete()
            participant_usernames = request.POST.getlist('participants')
            for username in participant_usernames:
                try:
                    user = User.objects.get(username__iexact=username)
                    MeetingAttendance.objects.create(meeting=meeting, user=user)
                except User.DoesNotExist:
                    pass
            
            
            return redirect('schedule')
    else:
        form = MeetingForm(instance=meeting)

    all_users = User.objects.all().order_by('first_name')
    current_participants = [a.user for a in meeting.meetingattendance_set.all()]

    return render(request, 'schedule/edit_meeting.html', {
        'form': form,
        'meeting': meeting,
        'all_users': all_users,
        'current_participants': current_participants,
    })


# Delete meeting view (adapted from Week 8, Slide 32)
@login_required
def delete_meeting(request, meeting_id):
    meeting = get_object_or_404(Meeting, meeting_id=meeting_id)

    # Only the creator or an admin can delete
    if request.user != meeting.created_by and not request.user.is_staff:
        return redirect('schedule')

    if request.method == 'POST':
        meeting.delete()
        return redirect('schedule')

    return render(request, 'schedule/delete_meeting.html', {'meeting': meeting})