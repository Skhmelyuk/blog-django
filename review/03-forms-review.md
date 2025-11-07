# Перевірка форм Django

## 1. CommentForm (comments/forms.py)

### Код студента (ДО виправлення):

```python
from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent resize-none',
                'rows': 4,
                'placeholder': 'Напишіть свій коментар....' 
            })
        }
        labels = {
            'content': 'Ваш коментар'
        }

    def clean_content(self):
        content = self.cleaned_data.get('content')
        if not content or content.strip() == '':
            raise forms.ValidationError('Коментар не може бути порожнім')
        if len(content) < 3:
            raise forms.ValidationError('Коментар занадто короткий (мінімум 3 символи)')
        if len(content) > 500:
            raise forms.ValidationError('Коментар занадто довгий (максимум 500 символів)')
        # ❌ КРИТИЧНА ПОМИЛКА: відсутній return!
```

### Оцінка: ❌ **3/10** - Критична помилка

**Критична проблема:**
- ❌ **Відсутній `return content`** у методі `clean_content()` - це призводило до того, що коментарі не зберігалися!

**Позитивні моменти:**
- ✅ Використано Tailwind CSS класи для стилізації
- ✅ Додано валідацію довжини
- ✅ Перевірка на порожній контент

**Інші недоліки:**
- ⚠️ Можна використати вбудовані валідатори Django
- ⚠️ Повідомлення про помилки можна покращити

### Правильний варіант (ПІСЛЯ виправлення):

```python
from django import forms
from django.core.validators import MinLengthValidator, MaxLengthValidator
from .models import Comment


class CommentForm(forms.ModelForm):
    """Форма для додавання та редагування коментарів"""
    
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400 '
                         'focus:border-transparent resize-none transition-all',
                'rows': 4,
                'placeholder': 'Напишіть свій коментар (мінімум 3 символи)...',
                'maxlength': '500',  # HTML валідація
            })
        }
        labels = {
            'content': 'Ваш коментар'
        }
        error_messages = {
            'content': {
                'required': 'Будь ласка, введіть текст коментаря',
                'max_length': 'Коментар занадто довгий (максимум 500 символів)',
            }
        }
    
    def clean_content(self):
        """Валідація контенту коментаря"""
        content = self.cleaned_data.get('content')
        
        # Перевірка на порожній контент
        if not content or content.strip() == '':
            raise forms.ValidationError('Коментар не може бути порожнім')
        
        # Перевірка мінімальної довжини
        if len(content.strip()) < 3:
            raise forms.ValidationError(
                'Коментар занадто короткий. Мінімум 3 символи.'
            )
        
        # Перевірка максимальної довжини
        if len(content) > 500:
            raise forms.ValidationError(
                'Коментар занадто довгий. Максимум 500 символів.'
            )
        
        # Перевірка на спам (приклад)
        spam_words = ['spam', 'реклама', 'купити']
        if any(word in content.lower() for word in spam_words):
            raise forms.ValidationError(
                'Ваш коментар містить заборонені слова'
            )
        
        # ✅ ВАЖЛИВО: повертаємо очищений контент!
        return content.strip()
```

---

## 2. PostForm (main/forms.py)

### Аналіз коду студента:

Студент не надав файл `main/forms.py`, тому створимо правильний варіант.

### Правильний варіант:

```python
from django import forms
from django.core.validators import MinLengthValidator
from django.utils.text import slugify
from .models import Post, Category


class PostForm(forms.ModelForm):
    """Форма для створення та редагування постів"""
    
    class Meta:
        model = Post
        fields = ['title', 'slug', 'category', 'image', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'placeholder': 'Введіть заголовок поста',
                'maxlength': '100',
            }),
            'slug': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'placeholder': 'slug-posta (автоматично)',
            }),
            'category': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
            }),
            'image': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'accept': 'image/*',
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'rows': 15,
                'placeholder': 'Напишіть контент поста...',
            }),
        }
        labels = {
            'title': 'Заголовок',
            'slug': 'URL-адреса (slug)',
            'category': 'Категорія',
            'image': 'Зображення',
            'content': 'Контент',
        }
        help_texts = {
            'slug': 'Залиште порожнім для автоматичної генерації',
            'image': 'Рекомендований розмір: 1200x630 пікселів',
        }
    
    def __init__(self, *args, **kwargs):
        """Ініціалізація форми"""
        super().__init__(*args, **kwargs)
        # Робимо slug необов'язковим
        self.fields['slug'].required = False
    
    def clean_title(self):
        """Валідація заголовка"""
        title = self.cleaned_data.get('title')
        
        if not title or title.strip() == '':
            raise forms.ValidationError('Заголовок не може бути порожнім')
        
        if len(title.strip()) < 5:
            raise forms.ValidationError(
                'Заголовок занадто короткий. Мінімум 5 символів.'
            )
        
        # Перевірка на унікальність (якщо це новий пост)
        if not self.instance.pk:
            if Post.objects.filter(title__iexact=title).exists():
                raise forms.ValidationError(
                    'Пост з таким заголовком вже існує'
                )
        
        return title.strip()
    
    def clean_slug(self):
        """Валідація та автогенерація slug"""
        slug = self.cleaned_data.get('slug')
        title = self.cleaned_data.get('title')
        
        # Якщо slug не вказано, генеруємо з заголовка
        if not slug and title:
            slug = slugify(title)
        
        # Перевірка на унікальність
        if slug:
            existing = Post.objects.filter(slug=slug)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                # Додаємо номер до slug
                counter = 1
                new_slug = f"{slug}-{counter}"
                while Post.objects.filter(slug=new_slug).exists():
                    counter += 1
                    new_slug = f"{slug}-{counter}"
                slug = new_slug
        
        return slug
    
    def clean_image(self):
        """Валідація зображення"""
        image = self.cleaned_data.get('image')
        
        if image:
            # Перевірка розміру файлу (макс 5 МБ)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    'Розмір зображення не повинен перевищувати 5 МБ'
                )
            
            # Перевірка типу файлу
            allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if hasattr(image, 'content_type'):
                if image.content_type not in allowed_types:
                    raise forms.ValidationError(
                        'Дозволені лише зображення форматів: JPEG, PNG, GIF, WebP'
                    )
        
        return image
    
    def clean_content(self):
        """Валідація контенту"""
        content = self.cleaned_data.get('content')
        
        if not content or content.strip() == '':
            raise forms.ValidationError('Контент не може бути порожнім')
        
        if len(content.strip()) < 50:
            raise forms.ValidationError(
                'Контент занадто короткий. Мінімум 50 символів.'
            )
        
        return content.strip()
```

---

## 3. Форми для автентифікації (accounts/forms.py)

### Правильний варіант:

```python
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Profile


class UserRegistrationForm(UserCreationForm):
    """Форма реєстрації користувача"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                     'focus:outline-none focus:ring-2 focus:ring-teal-400',
            'placeholder': 'Email',
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'placeholder': "Ім'я користувача",
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                     'focus:outline-none focus:ring-2 focus:ring-teal-400',
            'placeholder': 'Пароль',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                     'focus:outline-none focus:ring-2 focus:ring-teal-400',
            'placeholder': 'Підтвердження пароля',
        })
    
    def clean_email(self):
        """Перевірка унікальності email"""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'Користувач з таким email вже існує'
            )
        return email


class UserLoginForm(AuthenticationForm):
    """Форма входу користувача"""
    
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                     'focus:outline-none focus:ring-2 focus:ring-teal-400',
            'placeholder': "Ім'я користувача",
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                     'focus:outline-none focus:ring-2 focus:ring-teal-400',
            'placeholder': 'Пароль',
        })
    )


class ProfileUpdateForm(forms.ModelForm):
    """Форма оновлення профілю"""
    
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'birth_date', 'location', 'website']
        widgets = {
            'avatar': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'accept': 'image/*',
            }),
            'bio': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'rows': 4,
                'placeholder': 'Розкажіть про себе...',
                'maxlength': '500',
            }),
            'birth_date': forms.DateInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'type': 'date',
            }),
            'location': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'placeholder': 'Ваше місто',
            }),
            'website': forms.URLInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg border border-gray-300 '
                         'focus:outline-none focus:ring-2 focus:ring-teal-400',
                'placeholder': 'https://example.com',
            }),
        }
    
    def clean_avatar(self):
        """Валідація аватара"""
        avatar = self.cleaned_data.get('avatar')
        
        if avatar:
            # Перевірка розміру (макс 2 МБ)
            if avatar.size > 2 * 1024 * 1024:
                raise forms.ValidationError(
                    'Розмір аватара не повинен перевищувати 2 МБ'
                )
            
            # Перевірка типу
            allowed_types = ['image/jpeg', 'image/png', 'image/gif']
            if hasattr(avatar, 'content_type'):
                if avatar.content_type not in allowed_types:
                    raise forms.ValidationError(
                        'Дозволені лише зображення форматів: JPEG, PNG, GIF'
                    )
        
        return avatar
```

---

## Загальні рекомендації для форм

### 1. **Завжди повертайте дані з clean методів**
```python
def clean_field(self):
    data = self.cleaned_data.get('field')
    # ... валідація ...
    return data  # ✅ ОБОВ'ЯЗКОВО!
```

### 2. **Використовуйте вбудовані валідатори**
```python
from django.core.validators import MinLengthValidator, MaxLengthValidator

content = models.TextField(
    validators=[MinLengthValidator(3), MaxLengthValidator(500)]
)
```

### 3. **Додавайте HTML5 валідацію**
```python
widgets = {
    'email': forms.EmailInput(attrs={
        'required': True,
        'type': 'email',
    })
}
```

### 4. **Перевіряйте розмір файлів**
```python
def clean_image(self):
    image = self.cleaned_data.get('image')
    if image and image.size > 5 * 1024 * 1024:
        raise forms.ValidationError('Файл занадто великий')
    return image
```

### 5. **Додавайте help_text**
```python
help_texts = {
    'slug': 'Залиште порожнім для автоматичної генерації',
}
```

---

## Підсумок по формам

| Форма | Оцінка | Основні проблеми |
|-------|--------|------------------|
| CommentForm (до виправлення) | 3/10 | ❌ Відсутній return у валідації |
| CommentForm (після виправлення) | 9/10 | ✅ Виправлено |
| PostForm | N/A | Не надано студентом |
| ProfileUpdateForm | N/A | Не надано студентом |

**Загальна оцінка форм: 6/10** - Задовільно (через критичну помилку)

**Після виправлення: 9/10** - Відмінно
