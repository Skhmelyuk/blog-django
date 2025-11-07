from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from .models import Post
import os


@receiver(post_delete, sender=Post)
def delete_post_image(sender, instance, **kwargs):
    """
    Автоматично видаляє файл зображення при видаленні поста
    """
    if instance.image:
        if os.path.isfile(instance.image.path):
            try:
                os.remove(instance.image.path)
            except Exception as e:
                print(f"Помилка при видаленні зображення: {e}")


@receiver(pre_save, sender=Post)
def delete_old_image_on_update(sender, instance, **kwargs):
    """
    Видаляє старе зображення при оновленні поста з новим зображенням
    """
    if not instance.pk:
        return False

    try:
        old_image = Post.objects.get(pk=instance.pk).image
    except Post.DoesNotExist:
        return False

    # Якщо зображення змінилося, видаляємо старе
    if old_image and old_image != instance.image:
        if os.path.isfile(old_image.path):
            try:
                os.remove(old_image.path)
            except Exception as e:
                print(f"Помилка при видаленні старого зображення: {e}")
