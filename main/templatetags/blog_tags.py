from django import template
from main.models import Post

register = template.Library()


@register.simple_tag
def posts_count_in_category(category):
    """
    Повертає кількість постів у категорії
    """
    return Post.objects.filter(category=category).count()


@register.simple_tag
def get_popular_posts(count=5):
    """
    Повертає найпопулярніші пости за кількістю переглядів
    """
    return Post.objects.order_by('-views')[:count]


@register.simple_tag(takes_context=True)
def user_greeting(context):
    """
    Повертає персоналізоване привітання
    """
    user = context.get('user')

    if user and user.is_authenticated:
        post_count = Post.objects.filter(author=user).count()
        return f"Привіт, {user.username}! У вас {post_count} постів"

    return "Привіт, гість! Увійдіть, щоб створювати пости"


@register.simple_tag
def blog_stats():
    """
    Повертає загальну статистику блогу
    """
    from django.contrib.auth.models import User

    total_posts = Post.objects.count()
    total_categories = Category.objects.count()
    total_authors = User.objects.filter(post__isnull=False).distinct().count()
    total_views = Post.objects.aggregate(total=models.Sum('views'))['total'] or 0

    return {
        'posts': total_posts,
        'categories': total_categories,
        'authors': total_authors,
        'views': total_views,
    }


@register.inclusion_tag('main/components/post_card.html')
def show_post_card(post, show_author=True):
    """
    Відображає картку поста
    """
    return {
        'post': post,
        'show_author': show_author,
    }

@register.inclusion_tag('main/components/recent_posts.html')
def show_recent_posts(count=5):
    """
    Відображає віджет з останніми постами
    """
    posts = Post.objects.order_by('-created_at')[:count]

    return {
        'recent_posts': posts,
    }