from django.contrib import admin
from django.urls import path, include  

urlpatterns = [
    path('admin/', admin.site.urls),
    path('schedule/', include('schedule.urls')),
    path('', include('accounts.urls')),
    path('messaging/', include('messaging.urls')),
    path('organisation/', include('organisation.urls')),
]