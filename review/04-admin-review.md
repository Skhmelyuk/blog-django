# Перевірка адміністративної панелі Django

## 1. CategoryAdmin (main/admin.py)

### Код студента:

```python
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
  list_display = ("id", "name", "slug" )
  prepopulated_fields = {"slug" : ("name", )}
```

### Оцінка: ✅ **9/10** - Відмінно

**Позитивні моменти:**
- ✅ Використано декоратор `@admin.register`
- ✅ Додано `prepopulated_fields` для автоматичної генерації slug
- ✅ Відображаються всі важливі поля

**Незначні недоліки:**
- ⚠️ Можна додати `list_filter` та `search_fields`

### Правильний варіант:

```python
from django.contrib import admin
from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Адміністрування категорій"""
    
    list_display = ('id', 'name', 'slug', 'post_count')
    list_display_links = ('id', 'name')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'slug')
    ordering = ('name',)
    
    def post_count(self, obj):
        """Кількість постів у категорії"""
        return obj.posts.count()
    post_count.short_description = 'Кількість постів'
    
    def get_queryset(self, request):
        """Оптимізація запитів"""
        qs = super().get_queryset(request)
        return qs.prefetch_related('posts')
```

---

## 2. PostAdmin (main/admin.py)

### Код студента (ДО виправлення):

```python
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
  list_display = ( "id", "title", "author", "image_tag", "created_at", "updated_at" )
  prepopulated_fields = {"slug" : ("title", )}
  list_editable = ("title", "author")
  list_filter = ("created_at", "updated_at", "category")
  search_fields = ("title", "content" )
  ordering = ("-created_at", )

  def image_tag(self, odj):  # ❌ ПОМИЛКА: odj замість obj
    if odj.image:
      return format_html(
        '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px" />',
         odj.image.url,
      )
    return format_html('<span>не має зображення</span>')

  image_tag.short_description = "Image"
```

### Оцінка: ⚠️ **7/10** - Добре, але є помилка

**Позитивні моменти:**
- ✅ Використано `list_editable` для швидкого редагування
- ✅ Додано фільтри та пошук
- ✅ Відображення зображення через `format_html`
- ✅ Правильне сортування

**Критичні недоліки:**
- ❌ **Опечатка в параметрі**: `odj` замість `obj`
- ⚠️ Можна додати `readonly_fields`
- ⚠️ Можна додати `fieldsets` для кращої організації

### Правильний варіант (ПІСЛЯ виправлення):

```python
from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Post, Category


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Адміністрування постів"""
    
    list_display = (
        'id', 
        'title', 
        'author', 
        'category',
        'image_tag', 
        'views',
        'comment_count',
        'created_at', 
        'updated_at'
    )
    list_display_links = ('id', 'title')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('category',)  # Краще редагувати категорію, ніж title
    list_filter = ('created_at', 'updated_at', 'category', 'author')
    search_fields = ('title', 'content', 'author__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'views', 'image_preview')
    date_hierarchy = 'created_at'
    list_per_page = 25
    
    fieldsets = (
        ('Основна інформація', {
            'fields': ('title', 'slug', 'category', 'author')
        }),
        ('Контент', {
            'fields': ('content', 'image', 'image_preview')
        }),
        ('Статистика', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_tag(self, obj):  # ✅ ВИПРАВЛЕНО: obj замість odj
        """Мініатюра зображення в списку"""
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; '
                'object-fit: cover; border-radius: 4px;" />',
                obj.image.url,
            )
        return format_html('<span style="color: #999;">немає зображення</span>')
    image_tag.short_description = "Зображення"
    
    def image_preview(self, obj):
        """Повний перегляд зображення"""
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 300px; '
                'border-radius: 8px;" />',
                obj.image.url,
            )
        return format_html('<span>Зображення не завантажено</span>')
    image_preview.short_description = "Попередній перегляд"
    
    def comment_count(self, obj):
        """Кількість коментарів"""
        return obj.comments.count()
    comment_count.short_description = 'Коментарі'
    
    def get_queryset(self, request):
        """Оптимізація запитів"""
        qs = super().get_queryset(request)
        return qs.select_related('category', 'author').prefetch_related('comments')
    
    actions = ['make_featured', 'reset_views']
    
    def make_featured(self, request, queryset):
        """Зробити пости популярними (приклад дії)"""
        updated = queryset.update(views=1000)
        self.message_user(request, f'{updated} постів оновлено')
    make_featured.short_description = 'Зробити популярними'
    
    def reset_views(self, request, queryset):
        """Скинути перегляди"""
        updated = queryset.update(views=0)
        self.message_user(request, f'Перегляди скинуто для {updated} постів')
    reset_views.short_description = 'Скинути перегляди'
```

---

## 3. CommentAdmin (comments/admin.py)

### Код студента:

```python
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Адмін-панель для коментарів"""
    list_display = ('author', 'post', 'content_preview', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at', 'updated_at')
    search_fields = ('author__username', 'post__title', 'content')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Основна інформація', {
            'fields': ('post', 'author', 'content')
        }),
        ('Статус', {
            'fields': ('is_active',)
        }),
        ('Системна інформація', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def content_preview(self, obj):
        """Попередній перегляд контенту"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Текст коментаря'

    actions = ['activate_comments', 'deactivate_comments']

    def activate_comments(self, request, queryset):
        """Активувати коментарі"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'Активовано {updated} коментарів')
    activate_comments.short_description = 'Активувати вибрані коментарі'

    def deactivate_comments(self, request, queryset):
        """Деактивувати коментарі"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'Деактивовано {updated} коментарів')
    deactivate_comments.short_description = 'Деактивувати вибрані коментарі'
```

### Оцінка: ✅ **10/10** - Ідеально!

**Позитивні моменти:**
- ✅ Відмінно організовані fieldsets
- ✅ Додано custom actions для модерації
- ✅ Використано date_hierarchy
- ✅ Правильні readonly_fields
- ✅ Інформативний content_preview
- ✅ Всі необхідні фільтри та пошук

**Це взірцевий приклад адміністрування!**

### Можливі покращення (необов'язкові):

```python
from django.contrib import admin
from django.utils.html import format_html
from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Адмін-панель для коментарів"""
    
    list_display = (
        'id',
        'author_link',
        'post_link',
        'content_preview',
        'status_badge',
        'created_at'
    )
    list_display_links = ('id', 'content_preview')
    list_filter = ('is_active', 'created_at', 'updated_at', 'post__category')
    search_fields = ('author__username', 'post__title', 'content')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'
    list_per_page = 50
    
    fieldsets = (
        ('Основна інформація', {
            'fields': ('post', 'author', 'content')
        }),
        ('Статус', {
            'fields': ('is_active',)
        }),
        ('Системна інформація', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def author_link(self, obj):
        """Посилання на автора"""
        return format_html(
            '<a href="/admin/auth/user/{}/change/">{}</a>',
            obj.author.id,
            obj.author.username
        )
    author_link.short_description = 'Автор'
    
    def post_link(self, obj):
        """Посилання на пост"""
        return format_html(
            '<a href="/admin/main/post/{}/change/">{}</a>',
            obj.post.id,
            obj.post.title[:30]
        )
    post_link.short_description = 'Пост'
    
    def content_preview(self, obj):
        """Попередній перегляд контенту"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Текст коментаря'
    
    def status_badge(self, obj):
        """Статус у вигляді бейджа"""
        if obj.is_active:
            return format_html(
                '<span style="background-color: #28a745; color: white; '
                'padding: 3px 10px; border-radius: 12px; font-size: 11px;">'
                'Активний</span>'
            )
        return format_html(
            '<span style="background-color: #dc3545; color: white; '
            'padding: 3px 10px; border-radius: 12px; font-size: 11px;">'
            'Неактивний</span>'
        )
    status_badge.short_description = 'Статус'
    
    def get_queryset(self, request):
        """Оптимізація запитів"""
        qs = super().get_queryset(request)
        return qs.select_related('author', 'post', 'author__profile')
    
    actions = ['activate_comments', 'deactivate_comments', 'delete_spam']
    
    def activate_comments(self, request, queryset):
        """Активувати коментарі"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'Активовано {updated} коментарів')
    activate_comments.short_description = 'Активувати вибрані коментарі'
    
    def deactivate_comments(self, request, queryset):
        """Деактивувати коментарі"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'Деактивовано {updated} коментарів')
    deactivate_comments.short_description = 'Деактивувати вибрані коментарі'
    
    def delete_spam(self, request, queryset):
        """Видалити спам"""
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'Видалено {count} коментарів')
    delete_spam.short_description = 'Видалити як спам'
```

---

## 4. ProfileAdmin (accounts/admin.py)

### Код студента (ДО виправлення):

```python
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Окрема адмінка для Profile"""
    list_display = ('user', 'location', 'birth_date', 'has_avatar', 'avatar_tag', 'created_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'user__email', 'location', 'bio')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Користувач', {
            'fields': ('user',)
        }),
        ('Основна інформація', {
            'fields': ('avatar', 'bio', 'birth_date', 'location', 'website')
        }),
        ('Системна інформація', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def avatar_tag(self, odj):  # ❌ ПОМИЛКА: odj замість obj
        if odj.avatar:
            return format_html(
            '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px" />',
            odj.avatar.url,
        )
        return format_html('<span>не має зображення</span>')
    
    def has_avatar(self, obj):
        """Чи є аватар"""
        return bool(obj.avatar)

    avatar_tag.short_description = "Аватар картинка"
    has_avatar.boolean = True
    has_avatar.short_description = 'Аватар'
```

### Оцінка: ⚠️ **8/10** - Дуже добре, але є помилка

**Позитивні моменти:**
- ✅ Добре організовані fieldsets
- ✅ Використано boolean поле для has_avatar
- ✅ Правильні фільтри та пошук

**Критичні недоліки:**
- ❌ **Опечатка в параметрі**: `odj` замість `obj`

### Правильний варіант (ПІСЛЯ виправлення):

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Profile


class ProfileInline(admin.StackedInline):
    """Inline для відображення профілю в адмінці користувача"""
    model = Profile
    can_delete = False
    verbose_name = 'Профіль'
    verbose_name_plural = 'Профіль'
    
    fields = ('avatar', 'bio', 'birth_date', 'location', 'website', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    extra = 0
    classes = ('collapse',)


# Розреєстровуємо стандартний UserAdmin
admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Розширена адмінка для User з профілем"""
    inlines = (ProfileInline,)
    
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'date_joined',
        'get_location'
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'profile__location')
    
    def get_location(self, obj):
        """Відображення міста з профілю"""
        return obj.profile.location if hasattr(obj, 'profile') and obj.profile.location else '-'
    get_location.short_description = 'Місто'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Окрема адмінка для Profile"""
    
    list_display = (
        'user',
        'location',
        'birth_date',
        'has_avatar',
        'avatar_tag',
        'created_at'
    )
    list_display_links = ('user',)
    list_filter = ('created_at', 'updated_at', 'location')
    search_fields = ('user__username', 'user__email', 'location', 'bio')
    readonly_fields = ('created_at', 'updated_at', 'avatar_preview')
    
    fieldsets = (
        ('Користувач', {
            'fields': ('user',)
        }),
        ('Основна інформація', {
            'fields': ('avatar', 'avatar_preview', 'bio', 'birth_date', 'location', 'website')
        }),
        ('Системна інформація', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def avatar_tag(self, obj):  # ✅ ВИПРАВЛЕНО: obj замість odj
        """Мініатюра аватара в списку"""
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; '
                'object-fit: cover; border-radius: 50%;" />',
                obj.avatar.url,
            )
        return format_html('<span style="color: #999;">немає аватара</span>')
    avatar_tag.short_description = "Аватар"
    
    def avatar_preview(self, obj):
        """Повний перегляд аватара"""
        if obj.avatar:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px; '
                'border-radius: 50%;" />',
                obj.avatar.url,
            )
        return format_html('<span>Аватар не завантажено</span>')
    avatar_preview.short_description = "Попередній перегляд"
    
    def has_avatar(self, obj):
        """Чи є аватар"""
        return bool(obj.avatar)
    has_avatar.boolean = True
    has_avatar.short_description = 'Аватар'
```

---

## Загальні рекомендації для Admin

### 1. **Уважно перевіряйте назви параметрів**
```python
# ❌ НЕПРАВИЛЬНО
def image_tag(self, odj):
    return odj.image.url

# ✅ ПРАВИЛЬНО
def image_tag(self, obj):
    return obj.image.url
```

### 2. **Оптимізуйте запити**
```python
def get_queryset(self, request):
    qs = super().get_queryset(request)
    return qs.select_related('author', 'category')
```

### 3. **Використовуйте fieldsets**
```python
fieldsets = (
    ('Основна інформація', {
        'fields': ('title', 'slug')
    }),
    ('Додатково', {
        'fields': ('created_at',),
        'classes': ('collapse',)
    }),
)
```

### 4. **Додавайте custom actions**
```python
actions = ['make_published', 'make_draft']

def make_published(self, request, queryset):
    queryset.update(status='published')
```

### 5. **Використовуйте format_html для безпеки**
```python
from django.utils.html import format_html

def image_tag(self, obj):
    return format_html('<img src="{}" />', obj.image.url)
```

---

## Підсумок по Admin

| Admin клас | Оцінка | Основні проблеми |
|------------|--------|------------------|
| CategoryAdmin | 9/10 | Можна додати фільтри |
| PostAdmin | 7/10 | ❌ Опечатка odj → obj |
| CommentAdmin | 10/10 | ✅ Ідеально! |
| ProfileAdmin | 8/10 | ❌ Опечатка odj → obj |

**Загальна оцінка Admin: 8.5/10** - Дуже добре

**Після виправлення: 9/10** - Відмінно
