from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils.text import slugify
from users.models import CustomUser
from .models import ChatRoom, ChatMessage

@login_required
def chat_room(request, room_name='global'):
    # Ensure starter public group channels exist
    global_room, _ = ChatRoom.objects.get_or_create(slug='global', defaults={'name': '🌐 Global Square', 'is_private': False})
    ChatRoom.objects.get_or_create(slug='study-hall', defaults={'name': '📐 Math & Science', 'is_private': False})
    ChatRoom.objects.get_or_create(slug='gaming-lounge', defaults={'name': '🎮 Gaming Lounge', 'is_private': False})

    room = get_object_or_404(ChatRoom, slug=room_name)

    # Block non-members from private DMs
    if room.is_private and request.user not in room.members.all():
        return redirect('chat_room', room_name='global')

    # Handle sending a message or a reply
    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        reply_id = request.POST.get('reply_to_id')
        if body:
            reply_msg = ChatMessage.objects.filter(id=reply_id, room=room).first() if reply_id else None
            ChatMessage.objects.create(room=room, sender=request.user, reply_to=reply_msg, body=body)
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'ok'})
            return redirect('chat_room', room_name=room.slug)

    public_rooms = ChatRoom.objects.filter(is_private=False)
    private_rooms = request.user.chat_rooms.filter(is_private=True)
    messages = room.messages.select_related('sender', 'reply_to__sender').all()[:100]
    all_users = CustomUser.objects.exclude(id=request.user.id)[:30]

    return render(request, 'chat/room.html', {
        'room': room,
        'public_rooms': public_rooms,
        'private_rooms': private_rooms,
        'chat_messages': messages,
        'all_users': all_users,
    })

@login_required
def create_group(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            slug = slugify(name) or 'group'
            base_slug = slug
            counter = 1
            while ChatRoom.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            room = ChatRoom.objects.create(name=f"# {name}", slug=slug, is_private=False)
            return redirect('chat_room', room_name=room.slug)
    return redirect('chat_room', room_name='global')

@login_required
def start_dm(request, username):
    target = get_object_or_404(CustomUser, username=username)
    if target == request.user:
        return redirect('chat_room', room_name='global')

    # Deterministic slug so both users always open the exact same DM room
    usernames = sorted([request.user.username, target.username])
    dm_slug = f"dm-{usernames[0]}-{usernames[1]}"
    room, created = ChatRoom.objects.get_or_create(
        slug=dm_slug,
        defaults={'name': f"DM: {usernames[0]} & {usernames[1]}", 'is_private': True}
    )
    room.members.add(request.user, target)
    return redirect('chat_room', room_name=room.slug)

@login_required
def fetch_messages(request, room_name):
    room = get_object_or_404(ChatRoom, slug=room_name)
    if room.is_private and request.user not in room.members.all():
        return JsonResponse({'error': 'forbidden'}, status=403)

    after_id = request.GET.get('after', 0)
    msgs = room.messages.filter(id__gt=after_id).select_related('sender', 'reply_to__sender')
    data = [{
        'id': m.id,
        'sender': m.sender.username,
        'body': m.body,
        'reply_sender': m.reply_to.sender.username if m.reply_to else None,
        'reply_body': m.reply_to.body[:60] if m.reply_to else None,
    } for m in msgs]
    return JsonResponse({'messages': data})
