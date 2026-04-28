from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm

# Signup view (Week 7, Slide 33)
def signup(request):
    form = CustomUserCreationForm()
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'New user "{username}" registered.')
            return redirect('login')
        messages.error(request, 'Some issues were found with the information you entered.')
    return render(request, 'accounts/signup.html', {
        'form': form,
    })

# Login view (Week 7, Slide 36)
def login(request):
    form = AuthenticationForm()
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data.get('username'),
                password=form.cleaned_data.get('password'),
            )
            if user is None:
                messages.error(request, 'Username and password do not match.')
                return render(request, 'accounts/login.html', {
                    'form': form,
                })
            auth_login(request, user)
            return redirect('schedule')
        messages.error(request, 'Some issues were found with the information you entered.')
    return render(request, 'accounts/login.html', {
        'form': form,
    })

# Logout view (Week 7, Slide 41)
@login_required
def logout(request):
    auth_logout(request)
    return redirect('login')