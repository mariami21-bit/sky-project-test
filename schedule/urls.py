from django.urls import path
from . import views

urlpatterns = [
    path('', views.schedule_page, name='schedule'),
    # Edit meeting URL (adapted from Week 8, Slide 28)
    path('edit/<int:meeting_id>/', views.edit_meeting, name='edit_meeting'),
    # Delete meeting URL (adapted from Week 8, Slide 32)
    path('delete/<int:meeting_id>/', views.delete_meeting, name='delete_meeting'),
]