from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from main.models import Post
from .models import Comment
from .forms import CommentForm


@login_required
def add_comment(request, post_id):
    """Додавання коментаря до поста"""
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()

            messages.success(request, 'Ваш коментар успішно додано!')
            return redirect('main:post_detail', id=post.id, slug=post.slug)
        else:
            messages.error(request, 'Помилка при додаванні коментаря. Перевірте дані.')

    return redirect('main:post_detail', id=post.id, slug=post.slug)


@login_required
def delete_comment(request, comment_id):
    """Видалення коментаря (тільки автор або адмін)"""
    comment = get_object_or_404(Comment, id=comment_id)
    post = comment.post

    # Перевіряємо, чи користувач є автором коментаря або адміном
    if request.user == comment.author or request.user.is_staff:
        comment.delete()
        messages.success(request, 'Коментар успішно видалено!')
    else:
        messages.error(request, 'Ви не маєте прав для видалення цього коментаря.')

    return redirect('main:post_detail', id=post.id, slug=post.slug)


@login_required
def edit_comment(request, comment_id):
    """Редагування коментаря (тільки автор)"""
    comment = get_object_or_404(Comment, id=comment_id)

    # Перевіряємо, чи користувач є автором коментаря
    if request.user != comment.author:
        return HttpResponseForbidden("Ви не можете редагувати цей коментар")

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Коментар успішно оновлено!')
            return redirect('main:post_detail', id=comment.post.id, slug=comment.post.slug)
    else:
        form = CommentForm(instance=comment)

    context = {
        'form': form,
        'comment': comment,
    }

    return render(request, 'comments/comment_edit.html', context)

