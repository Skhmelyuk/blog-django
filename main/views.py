from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Category
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from .forms import PostForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from comments.forms import CommentForm
import os

@login_required
def post_create(request):
  categories = Category.objects.all()
  
  if request.method == 'POST':
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
      post = form.save(commit=False)
      post.author = request.user
      post.save()
      messages.success(request, 'Пост успішно створений!')
      return redirect('main:post_detail', id=post.id, slug=post.slug)
  else:
    form = PostForm()

  return render(request, 'main/post_create.html', {'form': form, 'categories': categories})

@login_required
def post_delete(request, post_id):
    """Видалення поста (тільки автор або адмін)"""
    post = get_object_or_404(Post, id=post_id)

    # Перевіряємо, чи користувач є автором або адміном
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, 'Ви не маєте прав для видалення цього поста.')
        return redirect('main:post_detail', id=post.id, slug=post.slug)

    if request.method == 'POST':
        # Видаляємо пост (коментарі та зображення видаляться автоматично)
        post.delete()
        messages.success(request, 'Пост успішно видалено!')
        return redirect('main:post_list')

    context = {
        'post': post,
        'categories': Category.objects.all(),
    }

    return render(request, 'main/post_delete_confirm.html', context)


@login_required
def post_edit(request, post_id):
    """Редагування поста (тільки автор або адмін)"""
    post = get_object_or_404(Post, id=post_id)
    categories = Category.objects.all()

    # Перевіряємо, чи користувач є автором або адміном
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, 'Ви не маєте прав для редагування цього поста.')
        return redirect('main:post_detail', id=post.id, slug=post.slug)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Пост успішно оновлено!')
            return redirect('main:post_detail', id=post.id, slug=post.slug)
        else:
            messages.error(request, 'Помилка при оновленні поста. Перевірте дані.')
    else:
        form = PostForm(instance=post)

    context = {
        'form': form,
        'post': post,
        'categories': categories,
        'is_edit': True,
    }

    return render(request, 'main/post_create.html', context)

def post_list(request, category_slug=None):
  categories = Category.objects.all()
  posts = Post.objects.all()

  category = None
  search_query = None

  if category_slug:
    category = get_object_or_404(Category, slug=category_slug)
    posts = Post.objects.filter(category=category)


  search_query = request.GET.get('q')
  if search_query:
    posts = posts.filter(
      Q(title__icontains=search_query) |
      Q(content__icontains=search_query)
    )


  sort = request.GET.get('sort')
  if sort == 'new':
    posts = posts.order_by('-created_at')
  elif sort == 'old':
    posts = posts.order_by('created_at')
  elif sort == 'popular':
    posts = posts.order_by('-views')

  paginator = Paginator(posts, 3)
  page = request.GET.get('page')

  try:
    posts = paginator.page(page)
  except PageNotAnInteger:
    posts = paginator.page(1)
  except EmptyPage:
    posts = paginator.page(paginator.num_pages)


  context = {'posts': posts,
             'categories': categories,
             'category': category,
             'search_query': search_query
            }

  return render(request, 'main/post_list.html', context)


def post_detail(request, id, slug):

  # Отримуємо всі категорії
  categories = Category.objects.all()

  # Отримуємо пост який потрібно відобразити
  post = get_object_or_404(Post, id=id, slug=slug)

  # Збільшуємо лічильник переглядів
  post.views += 1
  post.save()

  # Отримуємо всі активні коментарі до поста
  comments = post.comments.filter(is_active=True).select_related('author', 'author__profile')
  comments_count = comments.count()

  # Форма для додавання коментаря
  comment_form = CommentForm()

  # Отримуємо подібні пости у кількості 4
  related_posts = Post.objects.filter(category=post.category).exclude(id=post.id)[:4]

  return render(request, 'main/post_details.html', {'post': post, 
                                                    'related_posts': related_posts, 
                                                    'categories': categories,
                                                    'comments': comments,
                                                    'comments_count': comments_count,
                                                    'comment_form': comment_form
                                                    })


