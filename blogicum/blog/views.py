from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from core.constants import POSTS_BY_PAGE

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Post, User


def public_posts():
    return Q(
        is_published=True, pub_date__lte=now(), category__is_published=True
    )


def posts_with_details():
    return Post.objects.select_related('author', 'category', 'location')


def visible_post(request, post_id):
    visibility = public_posts()
    if request.user.is_authenticated:
        visibility |= Q(author=request.user)
    posts = posts_with_details().filter(visibility)
    return get_object_or_404(posts, pk=post_id)


def render_post_list(request, template_name, posts, **context):
    posts = posts.annotate(comment_count=Count('comments'))
    paginator = Paginator(posts.order_by('-pub_date', '-pk'), POSTS_BY_PAGE)
    context['page_obj'] = paginator.get_page(request.GET.get('page'))
    return render(request, template_name, context)


def index(request):
    return render_post_list(
        request, 'blog/index.html', posts_with_details().filter(public_posts())
    )


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    posts = posts_with_details().filter(public_posts(), category=category)
    return render_post_list(
        request, 'blog/category.html', posts, category=category
    )


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = posts_with_details().filter(author=profile_user)
    if request.user != profile_user:
        posts = posts.filter(public_posts())
    return render_post_list(
        request, 'blog/profile.html', posts, profile=profile_user
    )


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )
    if form.is_valid():
        user = form.save()
        return redirect('blog:profile', username=user.username)
    return render(request, 'blog/user.html', {'form': form})


def render_post_detail(request, post, form):
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    })


def post_detail(request, post_id):
    return render_post_detail(
        request, visible_post(request, post_id), CommentForm()
    )


def save_post_form(request, post=None):
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=post,
    )
    if form.is_valid():
        publication = form.save(commit=False)
        publication.author = request.user
        publication.save()
        if post is None:
            return redirect('blog:profile', username=request.user.username)
        return redirect('blog:post_detail', post_id=publication.pk)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def create_post(request):
    return save_post_form(request)


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    return save_post_form(request, post)


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
@require_POST
def add_comment(request, post_id):
    post = visible_post(request, post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render_post_detail(request, post, form)


@login_required
def edit_comment(request, post_id, comment_id):
    post = visible_post(request, post_id)
    comment = get_object_or_404(post.comments, pk=comment_id)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    form = CommentForm(
        request.POST if request.method == 'POST' else None, instance=comment
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(
        request, 'blog/comment.html', {'form': form, 'comment': comment}
    )


@login_required
def delete_comment(request, post_id, comment_id):
    post = visible_post(request, post_id)
    comment = get_object_or_404(post.comments, pk=comment_id)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'comment': comment,
    })
