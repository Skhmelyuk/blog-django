from django import template
from main.models import Post

register = template.Library()

@register.simple_tag
def posts_count_in_category(category):
    """
    Повертає кількість постів у категорії
    """
    return Post.objects.filter(category=category).count()