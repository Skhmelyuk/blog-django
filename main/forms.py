from django import forms
from .models import Post
from django.utils.text import slugify
from unidecode import unidecode


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'slug', 'content', 'category', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent',
                'placeholder': 'Введіть заголовок поста...',
            }),
            'slug': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent',
                'placeholder': 'url-friendly-slug (залиште порожнім для автогенерації)',
            }),
            'category': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent',
            }),
            'image': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent',
                'accept': 'image/*',
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent resize-none',
                'rows': 12,
                'placeholder': 'Напишіть текст вашого поста...',
            }),
        }

        labels = {
            'title': 'Заголовок',
            'slug': 'URL (slug)',
            'category': 'Категорія',
            'image': 'Зображення',
            'content': 'Текст поста',
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['slug'].required = False
          

        def clean_title(self):
            """Валідація заголовка"""
            title = self.cleaned_data.get('title')

            if not title or not title.strip():
                raise forms.ValidationError('Заголовок не може бути порожнім')

            if len(title) < 5:
                raise forms.ValidationError('Заголовок занадто короткий (мінімум 5 символів)')

            if len(title) > 100:
                raise forms.ValidationError('Заголовок занадто довгий (максимум 100 символів)')

            return title.strip()

        def clean_slug(self):
            """Валідація та автогенерація slug"""
            slug = self.cleaned_data.get('slug')
            title = self.cleaned_data.get('title')

            # Якщо slug порожній, генеруємо його з заголовка
            if not slug or not slug.strip():
                if title:
                    slug = slugify(unidecode(title))
                else:
                    raise forms.ValidationError('Не вдалося згенерувати slug')

            # Перевіряємо унікальність slug (тільки для нових постів)
            if not self.instance.pk:  # Якщо це новий пост
                if Post.objects.filter(slug=slug).exists():
                    raise forms.ValidationError('Пост з таким slug вже існує')

            return slug

        def clean_content(self):
            """Валідація контенту"""
            content = self.cleaned_data.get('content')

            if not content or not content.strip():
                raise forms.ValidationError('Текст поста не може бути порожнім')

            if len(content) < 50:
                raise forms.ValidationError('Текст поста занадто короткий (мінімум 50 символів)')

            return content.strip()

        def clean_image(self):
            """Валідація зображення"""
            image = self.cleaned_data.get('image')

            if image:
                # Перевіряємо розмір файлу (максимум 5 МБ)
                if image.size > 5 * 1024 * 1024:
                    raise forms.ValidationError('Розмір зображення не повинен перевищувати 5 МБ')

                # Перевіряємо тип файлу
                if not image.content_type.startswith('image/'):
                    raise forms.ValidationError('Завантажте зображення (JPG, PNG, GIF)')

            return image