from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.http import JsonResponse
from config.profanity import roblox_filter
from .models import Thread, Comment, Space
from .forms import ThreadForm, SpaceForm

def forum_list(request):
    query = request.GET.get('q', '')
    space_name = request.GET.get('space', '')
    threads = Thread.objects.select_related('author', 'space').prefetch_related('upvotes', 'downvotes', 'comments__author')
    spaces = Space.objects.all()

    if space_name:
        threads = threads.filter(space__name__iexact=space_name)
    if query:
        threads = threads.filter(Q(title__icontains=query) | Q(body__icontains=query))

    for t in threads:
        t.top_answer = t.comments.filter(parent__isnull=True).annotate(
            num_upvotes=Count('upvotes')
        ).order_by('-num_upvotes', 'created_at').first()

    return render(request, 'forum/list.html', {
        'threads': threads,
        'spaces': spaces,
        'query': query,
        'active_space': space_name,
    })

@login_required
def create_thread(request):
    if request.method == 'POST':
        form = ThreadForm(request.POST, request.FILES)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.author = request.user
            thread.title = roblox_filter(thread.title)
            thread.body = roblox_filter(thread.body)
            thread.save()
            return redirect('forum_list')
    else:
        form = ThreadForm()
    return render(request, 'forum/create_thread.html', {'form': form})

@login_required
def create_space(request):
    if request.method == 'POST':
        form = SpaceForm(request.POST)
        if form.is_valid():
            space = form.save(commit=False)
            space.name = roblox_filter(space.name)
            space.description = roblox_filter(space.description)
            space.save()
            return redirect('forum_list')
    else:
        form = SpaceForm()
    return render(request, 'forum/create_space.html', {'form': form})

def thread_detail(request, thread_id):
    thread = get_object_or_404(Thread, id=thread_id)
    sort = request.GET.get('sort', 'top')

    top_comments = thread.comments.filter(parent__isnull=True).annotate(
        num_upvotes=Count('upvotes', distinct=True)
    )
    if sort == 'recent':
        top_comments = top_comments.order_by('-created_at')
    else:
        top_comments = top_comments.order_by('-num_upvotes', 'created_at')

    if thread.space:
        related_threads = Thread.objects.filter(space=thread.space).exclude(id=thread.id)[:6]
    else:
        related_threads = Thread.objects.exclude(id=thread.id)[:6]

    if request.method == 'POST' and request.user.is_authenticated:
        body = roblox_filter(request.POST.get('body', '').strip())
        image = request.FILES.get('image')
        if body or image:
            parent_id = request.POST.get('parent_id')
            parent_comment = get_object_or_404(Comment, id=parent_id) if parent_id else None
            Comment.objects.create(
                thread=thread,
                author=request.user,
                parent=parent_comment,
                body=body,
                image=image,
            )
            return redirect('thread_detail', thread_id=thread.id)

    return render(request, 'forum/detail.html', {
        'thread': thread,
        'top_comments': top_comments,
        'related_threads': related_threads,
        'sort': sort,
    })

@login_required
def vote_item(request, item_type, item_id, action):
    model = Thread if item_type == 'thread' else Comment
    item = get_object_or_404(model, id=item_id)

    if action == 'up':
        if request.user in item.upvotes.all():
            item.upvotes.remove(request.user)
            user_vote = None
        else:
            item.upvotes.add(request.user)
            item.downvotes.remove(request.user)
            user_vote = 'up'
    elif action == 'down':
        if request.user in item.downvotes.all():
            item.downvotes.remove(request.user)
            user_vote = None
        else:
            item.downvotes.add(request.user)
            item.upvotes.remove(request.user)
            user_vote = 'down'

    return JsonResponse({'score': item.score, 'user_vote': user_vote})
