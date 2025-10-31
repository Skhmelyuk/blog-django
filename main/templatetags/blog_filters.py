from django import template
import re

register = template.Library()

@register.filter
def reading_time(text):
    """
    Обчислює приблизний час читання статті.
    Середня швидкість читання: 200 слів/хвилину
    """
    # Видаляємо HTML теги
    text = re.sub(r'<[^>]+>', '', str(text))

    # Рахуємо слова
    words = len(text.split())

    # Обчислюємо час
    minutes = words / 200

    if minutes < 1:
        return "менше 1 хвилини"
    elif minutes < 2:
        return "1 хвилина"
    else:
        return f"{int(minutes)} хвилин"


@register.filter
def compact_views(value):
    """
    Скорочує великі числа переглядів:
    1000 → 1K
    1500 → 1.5K
    1000000 → 1M
    """
    try:
        value = int(value)
        if value >= 1000000:
            return f"{value / 1000000:.1f}M"
        elif value >= 1000:
            return f"{value / 1000:.1f}K"
        return str(value)
    except (ValueError, TypeError):
        return value

@register.filter
def time_ago(date):
    """
    Відображає час у форматі 'назад':
    - щойно
    - 5 хв тому
    - 2 год тому
    - 3 дн тому
    """
    from django.utils import timezone

    now = timezone.now()
    diff = now - date
    seconds = diff.total_seconds()

    if seconds < 60:
        return "щойно"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} хв тому"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} год тому"
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f"{days} дн тому"
    else:
        return date.strftime("%d.%m.%Y")


@register.filter
def highlight_search(text, query):
    """
    Підсвічує пошуковий запит у тексті, зберігаючи HTML-теги
    """
    from django.utils.safestring import mark_safe
    from django.utils.html import escape

    if not query:
        return mark_safe(str(text))

    text_str = str(text)
    query_str = str(query)
    
    # Видаляємо HTML-теги для пошуку
    text_without_tags = re.sub(r'<[^>]+>', '', text_str)
    
    # Якщо запит не знайдено в тексті без тегів, повертаємо оригінальний текст
    if query_str.lower() not in text_without_tags.lower():
        return mark_safe(text_str)
    
    # Підсвічуємо у тексті без тегів (case-insensitive)
    pattern = re.compile(re.escape(query_str), re.IGNORECASE)
    highlighted = pattern.sub(
        f'<mark class="bg-warning">{query_str}</mark>',
        text_without_tags
    )

    return mark_safe(highlighted)