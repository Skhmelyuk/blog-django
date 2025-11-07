# Перевірка представлень (Views) Django

## 1. View: post_list (main/views.py)

### Код студента:

```python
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
```

### Оцінка: ⚠️ **7/10** - Добре, але є недоліки

**Позитивні моменти:**

- ✅ Правильно реалізовано фільтрацію за категорією
- ✅ Використано Q об'єкти для пошуку
- ✅ Реалізовано пагінацію з обробкою помилок
- ✅ Додано сортування

**Недоліки:**

- ⚠️ **Попередження про UnorderedObjectListWarning** - відсутнє ordering у моделі
- ⚠️ Немає оптимізації запитів (select_related, prefetch_related)
- ⚠️ Можна додати кешування для категорій
- ⚠️ Немає обробки порожнього пошуку

### Правильний варіант:

```python
from django.core.cache import cache
from django.db.models import Q, Prefetch
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import render, get_object_or_404
from .models import Post, Category


def post_list(request, category_slug=None):
    """Список постів з фільтрацією, пошуком та пагінацією"""

    # Кешування категорій
    categories = cache.get('all_categories')
    if not categories:
        categories = Category.objects.all()
        cache.set('all_categories', categories, 60 * 15)  # 15 хвилин

    # Оптимізований запит з select_related - зменшує кількість SQL запитів:
    # - Завантажує дані категорії та автора одним JOIN запитом
    # - Замість 1 + N запитів виконується лише 1 запит
    # - Значно покращує продуктивність при відображенні списku постів
    posts = Post.objects.select_related('category', 'author').all()

    category = None
    search_query = None

    # Фільтрація за категорією
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        posts = posts.filter(category=category)

    # Пошук
    search_query = request.GET.get('q', '').strip()
    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query)
        )

    # Сортування (з дефолтним значенням)
    sort = request.GET.get('sort', 'new')
    sort_options = {
        'new': '-created_at',
        'old': 'created_at',
        'popular': '-views'
    }
    posts = posts.order_by(sort_options.get(sort, '-created_at'))

    # Пагінація
    paginator = Paginator(posts, 10)  # Збільшено до 10 постів
    page = request.GET.get('page', 1)

    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)

    context = {
        'posts': posts,
        'categories': categories,
        'category': category,
        'search_query': search_query,
        'current_sort': sort,
    }

    return render(request, 'main/post_list.html', context)
```

---

## 2. View: post_detail (main/views.py)

### Код студента:

```python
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
```

### Оцінка: ⚠️ **6/10** - Задовільно

**Позитивні моменти:**

- ✅ Використано `select_related` для оптимізації коментарів
- ✅ Правильно отримано пов'язані пости
- ✅ Фільтрація активних коментарів

**Критичні недоліки:**

- ❌ **Проблема з форматуванням**: `post.views +=1` (виправлено)
- ❌ **Race condition** при збільшенні переглядів
- ⚠️ Немає оптимізації для поста (select_related)
- ⚠️ Немає оптимізації для related_posts
- ⚠️ Категорії запитуються кожен раз

### Правильний варіант:

```python
from django.db.models import F
from django.core.cache import cache
from django.shortcuts import render, get_object_or_404
from .models import Post, Category
from comments.forms import CommentForm


def post_detail(request, id, slug):
    """Детальна сторінка поста"""

    # Кешування категорій
    categories = cache.get('all_categories')
    if not categories:
        categories = Category.objects.all()
        cache.set('all_categories', categories, 60 * 15)

    # Оптимізований запит для поста
    post = get_object_or_404(
        Post.objects.select_related('category', 'author', 'author__profile'),
        id=id,
        slug=slug
    )

    # Безпечне збільшення переглядів (без race condition)
    Post.objects.filter(id=post.id).update(views=F('views') + 1)
    post.refresh_from_db()

    # Оптимізований запит для коментарів
    comments = post.comments.filter(
        is_active=True
    ).select_related(
        'author',
        'author__profile'
    ).order_by('-created_at')

    comments_count = comments.count()

    # Форма для додавання коментаря
    comment_form = CommentForm()

    # Оптимізований запит для подібних постів
    related_posts = Post.objects.filter(
        category=post.category
    ).exclude(
        id=post.id
    ).select_related(
        'category',
        'author'
    ).only(
        'id', 'title', 'slug', 'image', 'content', 'created_at'
    )[:4]

    context = {
        'post': post,
        'related_posts': related_posts,
        'categories': categories,
        'comments': comments,
        'comments_count': comments_count,
        'comment_form': comment_form,
    }

    return render(request, 'main/post_details.html', context)
```

---

## 3. View: post_create (main/views.py)

### Код студента:

```python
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
```

### Оцінка: ✅ **8/10** - Дуже добре

**Позитивні моменти:**

- ✅ Використано декоратор `@login_required`
- ✅ Правильно обробляються файли (`request.FILES`)
- ✅ Додано повідомлення для користувача
- ✅ Автор встановлюється автоматично

**Недоліки:**

- ⚠️ Немає обробки помилок форми
- ⚠️ Категорії запитуються навіть при POST

### Правильний варіант:

```python
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import Category
from .forms import PostForm


@login_required
def post_create(request):
    """Створення нового поста"""

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Пост успішно створений!')
            return redirect('main:post_detail', id=post.id, slug=post.slug)
        else:
            messages.error(request, 'Помилка при створенні поста. Перевірте дані.')
    else:
        form = PostForm()

    categories = Category.objects.all()

    context = {
        'form': form,
        'categories': categories,
    }

    return render(request, 'main/post_create.html', context)
```

---

## 4. View: post_edit (main/views.py)

### Код студента:

```python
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
```

### Оцінка: ✅ **9/10** - Відмінно

**Позитивні моменти:**

- ✅ Правильна перевірка прав доступу
- ✅ Обробка помилок форми
- ✅ Використання одного шаблону для створення та редагування
- ✅ Інформативні повідомлення

**Незначні недоліки:**

- ⚠️ Можна використати декоратор для перевірки прав

### Правильний варіант (з декоратором):

```python
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from .models import Post, Category
from .forms import PostForm


def user_is_post_author(function):
    """Декоратор для перевірки, чи користувач є автором поста"""
    def wrap(request, *args, **kwargs):
        post = get_object_or_404(Post, id=kwargs.get('post_id'))
        if request.user == post.author or request.user.is_staff:
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'Ви не маєте прав для виконання цієї дії.')
            return redirect('main:post_detail', id=post.id, slug=post.slug)
    return wrap


@login_required
@user_is_post_author
def post_edit(request, post_id):
    """Редагування поста (тільки автор або адмін)"""
    post = get_object_or_404(Post, id=post_id)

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

    categories = Category.objects.all()

    context = {
        'form': form,
        'post': post,
        'categories': categories,
        'is_edit': True,
    }

    return render(request, 'main/post_create.html', context)
```

---

## 5. View: post_delete (main/views.py)

### Код студента:

```python
@login_required
def post_delete(request, post_id):
    """Видалення поста (тільки автор або адмін)"""
    post = get_object_or_404(Post, id=post_id)

    # Перевіряємо, чи користувач є автором або адміном
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, 'Ви не маєте прав для видалення цього поста.')
        return redirect('main:post_detail', id=post.id, slug=post.slug)

    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Пост успішно видалено!')
        return redirect('main:post_list')

    context = {
        'post': post,
        'categories': Category.objects.all(),
    }

    return render(request, 'main/post_delete_confirm.html', context)
```

### Оцінка: ✅ **8/10** - Дуже добре

**Позитивні моменти:**

- ✅ Правильна перевірка прав
- ✅ Підтвердження видалення через GET/POST
- ✅ Інформативні повідомлення

**Недоліки:**

- ⚠️ Можна використати той самий декоратор
- ⚠️ Немає видалення пов'язаних файлів

### Правильний варіант:

```python
import os
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .models import Post, Category


@login_required
@user_is_post_author
def post_delete(request, post_id):
    """Видалення поста (тільки автор або адмін)"""
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'POST':
        # Видалення зображення з файлової системи
        if post.image:
            if os.path.isfile(post.image.path):
                os.remove(post.image.path)

        post.delete()
        messages.success(request, 'Пост успішно видалено!')
        return redirect('main:post_list')

    context = {
        'post': post,
        'categories': Category.objects.all(),
    }

    return render(request, 'main/post_delete_confirm.html', context)
```

---

## Загальні рекомендації для Views

### 1. **Оптимізація запитів**

- Використовуйте `select_related()` для ForeignKey
- Використовуйте `prefetch_related()` для ManyToMany
- Використовуйте `only()` та `defer()` для вибору полів

### 2. **Кешування**

- Кешуйте часто використовувані дані (категорії, налаштування)
- Використовуйте Redis або Memcached для продакшену

### 3. **Обробка помилок**

- Завжди обробляйте помилки форм
- Додавайте інформативні повідомлення

### 4. **Безпека**

- Використовуйте декоратори для перевірки прав
- Уникайте race conditions (використовуйте F() expressions)

### 5. **Код-стиль**

- Додавайте docstrings до функцій
- Використовуйте описові назви змінних
- Дотримуйтесь PEP 8

---

## Підсумок по Views

| View        | Оцінка | Основні проблеми                     |
| ----------- | ------ | ------------------------------------ |
| post_list   | 7/10   | Відсутня оптимізація, попередження   |
| post_detail | 6/10   | Race condition, відсутня оптимізація |
| post_create | 8/10   | Немає обробки помилок                |
| post_edit   | 9/10   | Можна використати декоратор          |
| post_delete | 8/10   | Немає видалення файлів               |

**Загальна оцінка Views: 7.6/10** - Добре
