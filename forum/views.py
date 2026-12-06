from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.http import JsonResponse
from .models import Thread, Comment, Space
from .forms import ThreadForm, CommentForm

def forum_list(request):
    if not Space.objects.exists():
        for icon, name in [("📐", "Math"), ("🔬", "Science"), ("🪐", "Astronomy"), ("🧠", "Psychology"), ("🏛️", "Philosophy")]:
            Space.objects.create(icon=icon, name=name)

    query = request.GET.get('q', '')
    sort = request.GET.get('sort', 'recent')
    space_name = request.GET.get('space', '')
    threads = Thread.objects.select_related('author', 'space').prefetch_related('upvotes', 'downvotes', 'comments__author')

    if space_name:
        threads = threads.filter(space__name__iexact=space_name)
    if query:
        threads = threads.filter(Q(title__icontains=query) | Q(body__icontains=query) | Q(author__username__icontains=query))
    if sort == 'top':
        threads = threads.annotate(num_upvotes=Count('upvotes', distinct=True)).order_by('-num_upvotes', '-created_at')

    return render(request, 'forum/list.html', {
        'threads': threads,
        'spaces': Space.objects.all(),
        'active_space': space_name,
        'query': query,
        'sort': sort,
    })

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

    # Fetch related questions (same Space first, excluding current thread)
    if thread.space:
        related_threads = Thread.objects.filter(space=thread.space).exclude(id=thread.id)[:6]
    else:
        related_threads = Thread.objects.exclude(id=thread.id)[:6]

    if request.method == 'POST' and request.user.is_authenticated:
        body = request.POST.get('body', '').strip()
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
def create_thread(request):
    if request.method == 'POST':
        post_type = request.POST.get('post_type', 'question')
        space_id = request.POST.get('space')
        space = Space.objects.filter(id=space_id).first() if space_id else None
        title = request.POST.get('title', '').strip()
        body = request.POST.get('body', '').strip()
        image = request.FILES.get('image')

        # For regular posts without a separate headline, use the first line of body as title
        if not title and body:
            title = body[:80] + ('...' if len(body) > 80 else '')

        if title:
            Thread.objects.create(
                author=request.user,
                space=space,
                post_type=post_type,
                title=title,
                body=body,
                image=image,
            )
            return redirect('forum_list')

    return render(request, 'forum/create_thread.html', {'spaces': Space.objects.all()})

@login_required
def create_space(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip().capitalize()
        icon = request.POST.get('icon', '🪐').strip() or '🪐'
        if name:
            Space.objects.get_or_create(name=name, defaults={'icon': icon, 'creator': request.user})
    return redirect('forum_list')

def vote_item(request, item_type, item_id, action):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'login_required'}, status=401)

    model = Thread if item_type == 'thread' else Comment
    obj = get_object_or_404(model, id=item_id)

    if action == 'up':
        obj.downvotes.remove(request.user)
        if request.user in obj.upvotes.all():
            obj.upvotes.remove(request.user)
        else:
            obj.upvotes.add(request.user)
    elif action == 'down':
        obj.upvotes.remove(request.user)
        if request.user in obj.downvotes.all():
            obj.downvotes.remove(request.user)
        else:
            obj.downvotes.add(request.user)

    user_vote = None
    if request.user in obj.upvotes.all():
        user_vote = 'up'
    elif request.user in obj.downvotes.all():
        user_vote = 'down'

    return JsonResponse({'score': obj.score(), 'user_vote': user_vote})
