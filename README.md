# 📝 Django Blog Platform

Сучасна платформа для ведення блогу, побудована на Django з красивим інтерфейсом на базі Tailwind CSS та DaisyUI.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Django](https://img.shields.io/badge/django-5.0+-green.svg)
![Tailwind CSS](https://img.shields.io/badge/tailwindcss-4.0-38bdf8.svg)

## ✨ Особливості

### 📱 Функціонал

- ✅ **Система постів** - створення, редагування, видалення постів з підтримкою Markdown
- 🏷️ **Категорії** - організація постів за категоріями з підрахунком кількості
- 🔍 **Пошук** - повнотекстовий пошук по заголовках та вмісту постів
- 💬 **Коментарі** - система коментування з можливістю редагування та видалення
- 👤 **Автентифікація** - реєстрація, вхід, профілі користувачів з аватарами
- 📊 **Статистика** - лічильники переглядів, час читання, дата публікації
- 🔗 **Схожі пости** - автоматичні рекомендації на основі категорій
- 📄 **Пагінація** - зручна навігація по сторінках
- 🎨 **Сортування** - за датою (нові/старі) та популярністю

### 🎨 Дизайн

- 🌈 **Сучасний UI** - градієнти, анімації, hover ефекти
- 📱 **Responsive** - адаптивний дизайн для всіх пристроїв
- 🎭 **Анімації** - плавні переходи та fade-in ефекти
- 💎 **Компоненти** - переиспользуемые UI компоненти
- 🎯 **UX** - інтуїтивний інтерфейс з чіткою візуальною ієрархією
- 🔄 **Sticky Header** - прилипаючий header з backdrop blur
- 📜 **Custom Scrollbar** - стилізований скролбар з градієнтом

### 🛠️ Технічні можливості

- 🔐 **Безпека** - CSRF захист, валідація форм, permissions
- 📧 **Email** - підтримка відправки email (налаштовується)
- 🖼️ **Медіа** - завантаження та обробка зображень
- 🏗️ **Signals** - автоматичне створення профілів користувачів
- 📦 **Management Commands** - команди для наповнення БД тестовими даними
- 🎨 **Custom Filters** - власні template filters (час читання, компактні перегляди, highlight)
- 🏷️ **Custom Tags** - template tags для підрахунку постів в категоріях

## 🚀 Швидкий старт

### Вимоги

- Python 3.8+
- Node.js 14+ (для Tailwind CSS)
- pip
- virtualenv (рекомендовано)

### Встановлення

1. **Клонуйте репозиторій**

```bash
git clone https://github.com/yourusername/blogweb-django.git
cd blogweb-django
```

2. **Створіть віртуальне середовище**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Встановіть залежності Python**

```bash
pip install -r requirements.txt
```

4. **Налаштуйте змінні середовища**
   Створіть файл `.env` в корені проекту:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

5. **Виконайте міграції**

```bash
python manage.py migrate
```

6. **Створіть суперкористувача**

```bash
python manage.py createsuperuser
```

7. **Наповніть БД тестовими даними (опціонально)**

```bash
python manage.py populate_categories
python manage.py seed_products
```

8. **Запустіть Tailwind CSS (в окремому терміналі)**

```bash
python manage.py tailwind start
```

9. **Запустіть сервер розробки**

```bash
python manage.py runserver
```

Відкрийте браузер за адресою: `http://127.0.0.1:8000/`

## 📁 Структура проекту

```
blogweb-django/
├── accounts/              # Додаток автентифікації
│   ├── forms.py          # Форми реєстрації та профілю
│   ├── models.py         # Модель Profile
│   ├── views.py          # Views для auth
│   └── templates/        # Шаблони login, register, profile
├── comments/             # Додаток коментарів
│   ├── forms.py          # Форма коментаря
│   ├── models.py         # Модель Comment
│   ├── views.py          # CRUD для коментарів
│   └── templates/        # Шаблони коментарів
├── main/                 # Головний додаток
│   ├── models.py         # Моделі Category, Post
│   ├── views.py          # Views для постів
│   ├── forms.py          # Форми постів
│   ├── filters.py        # Custom template filters
│   ├── signals.py        # Signals для Profile
│   ├── templatetags/     # Custom template tags
│   ├── management/       # Management commands
│   └── templates/        # Шаблони постів
├── review/               # Додаток відгуків (опціонально)
├── theme/                # Tailwind CSS конфігурація
│   └── static_src/       # Вихідні CSS файли
├── static/               # Статичні файли
├── media/                # Завантажені медіа файли
├── config/               # Налаштування проекту
│   ├── settings.py       # Основні налаштування
│   ├── urls.py           # URL конфігурація
│   └── wsgi.py           # WSGI конфігурація
├── requirements.txt      # Python залежності
├── manage.py             # Django management script
└── README.md             # Цей файл
```

## 🎨 Технології

### Backend

- **Django 5.0+** - Web framework
- **Python 3.8+** - Мова програмування
- **SQLite** - База даних (за замовчуванням)
- **Pillow** - Обробка зображень
- **python-decouple** - Управління конфігурацією
- **Unidecode** - Транслітерація для slug

### Frontend

- **Tailwind CSS 4.0** - CSS framework
- **DaisyUI 5.3** - UI компоненти
- **PostCSS** - CSS обробка
- **Custom CSS** - Додаткові стилі та анімації

### Інструменти розробки

- **django-tailwind** - Інтеграція Tailwind з Django
- **django-browser-reload** - Автоматичне оновлення браузера

## 📝 Основні моделі

### Post (Пост)

```python
- title: CharField - Заголовок
- slug: SlugField - URL-friendly назва
- content: TextField - Вміст поста
- image: ImageField - Зображення
- category: ForeignKey - Категорія
- author: ForeignKey - Автор
- views: IntegerField - Кількість переглядів
- created_at: DateTimeField - Дата створення
- updated_at: DateTimeField - Дата оновлення
```

### Category (Категорія)

```python
- name: CharField - Назва категорії
- slug: SlugField - URL-friendly назва
```

### Comment (Коментар)

```python
- post: ForeignKey - Пост
- author: ForeignKey - Автор
- content: TextField - Текст коментаря
- created_at: DateTimeField - Дата створення
```

### Profile (Профіль)

```python
- user: OneToOneField - Користувач
- bio: TextField - Біографія
- avatar: ImageField - Аватар
- birth_date: DateField - Дата народження
```

## 🔧 Management Commands

### Наповнення категорій

```bash
python manage.py populate_categories
```

Створює базові категорії: Програмування, Веб-розробка, Бази даних, DevOps

### Генерація тестових постів

```bash
python manage.py seed_products
```

Створює 50 тестових постів з випадковими категоріями, авторами та датами

### Експорт постів

```bash
python manage.py export_posts
```

Експортує всі пости в JSON файл

## 🎯 API Endpoints

### Пости

- `GET /` - Список всіх постів
- `GET /<category-slug>/` - Пости за категорією
- `GET /<post-id>/<post-slug>/` - Деталі поста
- `GET /post/create/` - Створення поста (тільки для staff)
- `POST /post/create/` - Збереження нового поста
- `GET /<post-id>/edit/` - Редагування поста
- `POST /<post-id>/edit/` - Збереження змін
- `GET /<post-id>/delete/` - Видалення поста

### Коментарі

- `POST /comments/<post-id>/add/` - Додати коментар
- `GET /comments/<comment-id>/edit/` - Редагувати коментар
- `POST /comments/<comment-id>/edit/` - Зберегти зміни
- `POST /comments/<comment-id>/delete/` - Видалити коментар

### Автентифікація

- `GET /accounts/register/` - Реєстрація
- `POST /accounts/register/` - Створення акаунту
- `GET /accounts/login/` - Вхід
- `POST /accounts/login/` - Автентифікація
- `GET /accounts/logout/` - Вихід
- `GET /accounts/profile/` - Профіль користувача
- `POST /accounts/profile/` - Оновлення профілю

## 🎨 Кастомізація

### Зміна кольорової схеми

Відредагуйте файл `theme/static_src/src/styles.css`:

```css
/* Змініть основні кольори */
.bg-gradient-to-r {
  from-teal-600 to-emerald-600  /* Ваші кольори */
}
```

### Додавання нових категорій

Через Django Admin або командою:

```python
from main.models import Category
Category.objects.create(name="Нова категорія", slug="nova-kategoria")
```

## 🐛 Відомі проблеми

- ⚠️ Pagination warning для unordered QuerySet - додайте `.order_by('-created_at')` до QuerySet
- 🔍 Пошук працює тільки з кирилицею та латиницею

## 🤝 Внесок

Вітаються pull requests! Для великих змін спочатку відкрийте issue для обговорення.

1. Fork проекту
2. Створіть feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit зміни (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Відкрийте Pull Request

## 👨‍💻 Автор

**Skhmelyuk**

- GitHub: [@Skhmelyuk](https://github.com/Skhmelyuk)
- Email: skhmelyuk1985@gmail.com

## 🙏 Подяки

- Django Team за чудовий framework
- Tailwind CSS за сучасний CSS framework
- DaisyUI за красиві UI компоненти

---

⭐ Якщо вам сподобався проект, поставте зірочку!
