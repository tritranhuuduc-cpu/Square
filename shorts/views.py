from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from config.profanity import roblox_filter
from .models import ShortVideo, ShortComment
from .forms import ShortVideoForm

def longs_feed(request):
    query = request.GET.get('q', '')
    videos = ShortVideo.objects.filter(video_type='long').select_related('creator').prefetch_related('likes', 'saves', 'comments')
    if query:
        videos = videos.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(creator__username__icontains=query)
        )
    return render(request, 'shorts/feed.html', {'shorts': videos, 'query': query})

def shorts_reel(request):
    query = request.GET.get('q', '')
    shorts = ShortVideo.objects.filter(video_type='short').select_related('creator').prefetch_related('likes', 'saves', 'comments__author')
    if query:
        shorts = shorts.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(creator__username__icontains=query)
        )
    return render(request, 'shorts/reel.html', {'shorts': shorts, 'query': query})

def video_detail(request, short_id):
    video = get_object_or_404(ShortVideo, id=short_id)
    suggested = ShortVideo.objects.filter(video_type='long').select_related('creator').exclude(id=video.id)[:8]
    return render(request, 'shorts/watch.html', {'video': video, 'suggested': suggested})

@login_required
def create_short(request):
    if request.method == 'POST':
        form = ShortVideoForm(request.POST, request.FILES)
        if form.is_valid():
            short = form.save(commit=False)
            short.creator = request.user
            short.title = roblox_filter(short.title)
            short.description = roblox_filter(short.description)
            short.save()
            if short.video_type == 'short':
                return redirect('shorts_reel')
            return redirect('shorts_feed')
    else:
        form = ShortVideoForm()
    return render(request, 'shorts/create_short.html', {'form': form})

@login_required
def toggle_like(request, short_id):
    short = get_object_or_404(ShortVideo, id=short_id)
    if request.user in short.likes.all():
        short.likes.remove(request.user)
        liked = False
    else:
        short.likes.add(request.user)
        liked = True
    return JsonResponse({'liked': liked, 'count': short.likes.count()})

@login_required
def toggle_save(request, short_id):
    short = get_object_or_404(ShortVideo, id=short_id)
    if request.user in short.saves.all():
        short.saves.remove(request.user)
        saved = False
    else:
        short.saves.add(request.user)
        saved = True
    return JsonResponse({'saved': saved, 'count': short.saves.count()})

def add_share(request, short_id):
    short = get_object_or_404(ShortVideo, id=short_id)
    short.shares += 1
    short.save()
    return JsonResponse({'count': short.shares})

@login_required
def comment_short(request, short_id):
    short = get_object_or_404(ShortVideo, id=short_id)
    if request.method == 'POST' and request.POST.get('body'):
        parent_id = request.POST.get('parent_id')
        parent_comment = get_object_or_404(ShortComment, id=parent_id) if parent_id else None
        ShortComment.objects.create(
            short=short,
            author=request.user,
            parent=parent_comment,
            body=roblox_filter(request.POST['body']),
        )
    if short.video_type == 'short':
        return redirect('shorts_reel')
    return redirect('video_detail', short_id=short.id)
