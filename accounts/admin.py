from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile
from django.utils.html import format_html


class ProfileInline(admin.StackedInline):
    """Inline для відображення профілю в адмінці користувача"""
    model = Profile
    can_delete = False
    verbose_name = 'Профіль'
    verbose_name_plural = 'Профіль'
    
    # Поля для відображення
    fields = ('avatar', 'bio', 'birth_date', 'location', 'website', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    
    # Додаткові налаштування
    extra = 0
    classes = ('collapse',)  # Згорнутий блок за замовчуванням


admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Розширена адмінка для User з профілем"""
    inlines = (ProfileInline,)
    
    # Список відображення
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined', 'get_location')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'profile__location')
    
    def get_location(self, obj):
        """Відображення міста з профілю"""
        return obj.profile.location if hasattr(obj, 'profile') and obj.profile.location else '-'
    get_location.short_description = 'Місто'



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

    def avatar_tag(self, odj):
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


