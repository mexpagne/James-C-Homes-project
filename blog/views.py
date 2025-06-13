from django.shortcuts import render, get_object_or_404, redirect
from .models import BlogPost, Comment, Reply, ToReply
from django.views.generic import ListView
from django.contrib import messages
from .forms import CommentForm, ReplyForm, ToReplyForm
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Q 


# Create your views here.
class BlogHome(ListView):
    queryset = BlogPost.objects.annotate().filter(published=True).order_by('-posted_on')
    template_name = 'blog/posts.html'
    context_object_name = 'blogposts'
    paginate_by = 6


def post_detail(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    session_key = f'viewed_post_{post.pk}'
    if not request.session.get(session_key, False):
        post.views += 1
        post.save()
        request.session[session_key] = True

    context = {'post': post}
    return render(request, 'blog/post_detail.html', context)

@login_required
def like_post(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    return JsonResponse({'liked': liked, 'likes_count': post.total_likes()})

def add_comment(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            if request.user.is_authenticated:
                comment.user = request.user
            comment.property = property
            comment.save()
            msg = "Your Comment was added successfully"
            messages.add_message(request, messages.SUCCESS, msg)
            return redirect('post_detail', pk=post.id)
    else:
        form = CommentForm()
        return render(request, 'blog/post_detail.html', {'form':form})


def add_reply(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            if request.user.is_authenticated:
                reply.user = request.user
            reply.comment = comment
            reply.save()
            message = "You replied to a comment now"
            messages.add_message(request, messages.SUCCESS, message)
            return redirect('post_detail', pk=comment.post.id)
    else:
        reply_form = ReplyForm()
        return render(request, 'blog/post_detail.html', {'reply_form':reply_form})


def add_to_reply(request, reply_id):
    reply = get_object_or_404(Reply, id=reply_id)
    if request.method == 'POST':
        form = ToReplyForm(request.POST)
        if form.is_valid():
            to_reply = form.save(commit=False)
            if request.user.is_authenticated:
                to_reply.user = request.user
            to_reply.reply = reply
            to_reply.save()
            message = 'Your contribution was added'
            messages.add_message(request, messages.SUCCESS, message)
            return redirect('post_detail', pk=reply.comment.post.id)
    else:
        to_form = ToReplyForm()
        return render(request, 'blog/post_detail.html', {'to_form':to_form})


def post_search(request):
    # Check if the search form was filled
    if request.method == 'POST':
        keyword = request.POST['keyword']
        keyword = BlogPost.objects.filter(Q(title__icontains=keyword) | Q(article__icontains=keyword))
        if not keyword:
            msg = 'Your search did not seem to bring up any results! Try a different input'
            messages.add_message(request, messages.SUCCESS, msg)
            return render(request, 'blog/post_search.html', {})
        else:
            return render(request, 'blog/post_search.html', {'keyword': keyword})
    else:
        return render(request, 'blog/post_search.html', {})