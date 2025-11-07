from django.db import models
from django.contrib.auth.models import User
from main.models import Post

class Comment(models.Model):
  post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='Пост')
  author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
  content = models.TextField(max_length=500, verbose_name='Текст коментаря')
  created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата створення')
  updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата оновлення')
  is_active = models.BooleanField(default=True, verbose_name='Активний')

  class Meta:
    verbose_name = 'Коментар'
    verbose_name_plural = 'Коментарі'
    ordering = ['-created_at']

  def __str__(self):
    return f'Коментар від {self.author.username} до {self.post.title}'



