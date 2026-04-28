from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from .models import Message


@login_required
def messages_page(request):
    if request.method == 'POST':
        sender = request.user

        receiver_username = request.POST.get('receiver', '').strip()
        subject = request.POST.get('subject', '')
        body = request.POST.get('body', '')
        status = request.POST.get('status', 'sent')

        try:
            receiver = User.objects.get(username__iexact=receiver_username)

            Message.objects.create(
                sender=sender,
                receiver=receiver,
                subject=subject,
                body=body,
                status=status
            )
            django_messages.success(request, f'Message sent to {receiver_username}!')

        except User.DoesNotExist:
            django_messages.error(request, f'User "{receiver_username}" does not exist.')

        return redirect('messages')

    # Get messages for the logged-in user
    received_messages = Message.objects.filter(receiver=request.user).order_by('-sent_at')
    sent_messages = Message.objects.filter(sender=request.user).order_by('-sent_at')
    
    # Combine for display
    all_messages = received_messages | sent_messages
    all_messages = all_messages.order_by('-sent_at')

    return render(request, 'messaging/messages.html', {  # Note: template path changed
        'received_messages': received_messages,
        'sent_messages': sent_messages,
        'all_messages': all_messages,
    })