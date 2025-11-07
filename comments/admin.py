from django.contrib import admin
from .models import Comment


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
