from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from config.profanity import roblox_filter
from forum.models import Comment
from .models import CustomUser, Report
from .forms import SignUpForm

def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('shorts_feed')
    else:
        form = SignUpForm()
    return render(request, 'users/signup.html', {'form': form})

def profile_view(request, username):
    profile_user = get_object_or_404(CustomUser, username=username)
    tab = request.GET.get('tab', 'questions')

    user_longs = profile_user.shorts.filter(video_type='long')
    user_shorts = profile_user.shorts.filter(video_type='short')
    user_questions = profile_user.threads.all()
    user_answers = Comment.objects.filter(author=profile_user, parent__isnull=True).select_related('thread')
    saved_videos = profile_user.saved_shorts.all()
    topics_list = [t.strip() for t in profile_user.knows_about.split(',') if t.strip()]

    return render(request, 'users/profile.html', {
        'profile_user': profile_user,
        'tab': tab,
        'user_longs': user_longs,
        'user_shorts': user_shorts,
        'user_questions': user_questions,
        'user_answers': user_answers,
        'saved_videos': saved_videos,
        'topics_list': topics_list,
    })

@login_required
def edit_profile(request):
    if request.method == 'POST':
        u = request.user
        u.credential = roblox_filter(request.POST.get('credential', '').strip())
        u.bio = roblox_filter(request.POST.get('bio', '').strip())
        u.employment = roblox_filter(request.POST.get('employment', '').strip())
        u.education = roblox_filter(request.POST.get('education', '').strip())
        u.location = roblox_filter(request.POST.get('location', '').strip())
        u.knows_about = roblox_filter(request.POST.get('knows_about', '').strip())
        if request.FILES.get('avatar'):
            u.avatar = request.FILES['avatar']
        u.save()
        return redirect('profile', username=u.username)
    return redirect('profile', username=request.user.username)

@login_required
def toggle_follow(request, username):
    target = get_object_or_404(CustomUser, username=username)
    if target != request.user:
        if target in request.user.following.all():
            request.user.following.remove(target)
            following = False
        else:
            request.user.following.add(target)
            following = True
        return JsonResponse({'following': following, 'followers_count': target.followers.count()})
    return JsonResponse({'error': 'Cannot follow yourself'}, status=400)

@login_required
def submit_report(request):
    if request.method == 'POST':
        content_type = request.POST.get('content_type', 'other')
        object_id = request.POST.get('object_id', '')
        reason = request.POST.get('reason', '').strip()
        if reason:
            Report.objects.create(
                reporter=request.user,
                content_type=content_type,
                object_id=object_id,
                reason=reason,
            )
            return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'Invalid report'}, status=400)
