# Перевірка шаблонів Django

## Загальна оцінка шаблонів: ✅ **9/10** - Відмінно!

Студент створив сучасний, красивий інтерфейс з використанням Tailwind CSS. Шаблони добре структуровані та використовують компоненти багаторазового використання.

---

## 1. Структура шаблонів

### Організація файлів:

```
templates/
├── main/
│   ├── base.html              # Базовий шаблон
│   ├── post_list.html         # Список постів
│   ├── post_details.html      # Детальна сторінка поста
│   ├── post_create.html       # Створення/редагування поста
│   └── post_delete_confirm.html  # Підтвердження видалення
├── comments/
│   ├── comment_list.html      # Список коментарів
│   └── comment_edit.html      # Редагування коментаря
└── accounts/
    ├── login.html             # Вхід
    ├── register.html          # Реєстрація
    └── profile.html           # Профіль користувача
```

### Оцінка структури: ✅ **10/10** - Ідеально організовано

---

## 2. Використання Tailwind CSS

### Позитивні моменти:
- ✅ Сучасний дизайн з використанням Tailwind CSS
- ✅ Responsive дизайн (mobile-first)
- ✅ Консистентні кольори та відступи
- ✅ Використання utility-класів
- ✅ Гарна типографіка

### Приклад з post_details.html:

```html
<article class="bg-white rounded-lg shadow-lg overflow-hidden mb-8 text-gray-700">
  <div class="p-8">
    <h1 class="text-4xl font-bold text-gray-800 mb-4">{{ post.title }}</h1>
    <p class="text-gray-600 text-[12px] py-2">Час читання: {{ post.content|reading_time }}</p>
    <div class="flex flex-wrap gap-4 text-sm text-gray-500 mb-6 pb-6 border-b border-gray-200">
      <span class="flex items-center gap-1">👤 {{ post.author }}</span>
      <span class="flex items-center gap-1">📅 {{ post.created_at|date:"d.m.Y H:i" }}</span>
      <span class="flex items-center gap-1">👁️ {{ post.views|compact_views }} переглядів</span>
    </div>
  </div>
</article>
```

### Оцінка дизайну: ✅ **9/10** - Відмінний дизайн

---

## 3. Використання Django Template Tags

### Custom Template Tags (blog_tags.py):

Студент створив власні template tags для розширення функціональності:

```python
# main/templatetags/blog_tags.py
from django import template

register = template.Library()

@register.filter(name='time_ago')
def time_ago(value):
    """Відображення часу у форматі 'X днів тому'"""
    # ... реалізація ...

@register.filter(name='reading_time')
def reading_time(content):
    """Обчислення часу читання"""
    # ... реалізація ...

@register.filter(name='compact_views')
def compact_views(views):
    """Компактне відображення переглядів (1.2K, 1.5M)"""
    # ... реалізація ...
```

### Оцінка: ✅ **10/10** - Відмінне використання custom tags

---

## 4. Компонент коментарів (comment_list.html)

### Код студента:

```html
<div class="mt-12 border-t border-gray-200 pt-8 text-gray-700">
  <!-- Заголовок секції коментарів -->
  <div class="flex items-center justify-between mb-8">
    <h2 class="text-2xl font-bold text-gray-800">
      Коментарі
      <span class="ml-2 text-lg font-normal text-gray-500">({{ comments_count }})</span>
    </h2>
  </div>

  <!-- Форма додавання коментаря (тільки для авторизованих) -->
  {% if user.is_authenticated %}
  <div class="mb-10 bg-gradient-to-br from-teal-50 to-emerald-50 rounded-2xl p-6 border border-teal-100">
    <div class="flex items-start gap-4">
      <!-- Аватар користувача -->
      <div class="flex-shrink-0">
        {% if user.profile.avatar %}
        <img src="{{ user.profile.avatar.url }}" alt="{{ user.username }}"
             class="w-12 h-12 rounded-full border-2 border-teal-400 object-cover" />
        {% else %}
        <div class="w-12 h-12 rounded-full border-2 border-teal-400 bg-teal-600 flex items-center justify-center">
          <span class="text-xl font-bold text-white">{{ user.username|first|upper }}</span>
        </div>
        {% endif %}
      </div>

      <!-- Форма -->
      <div class="flex-1">
        <form method="post" action="{% url 'comments:add_comment' post.id %}" class="space-y-4">
          {% csrf_token %}
          <div>
            {{ comment_form.content }}
            {% if comment_form.content.errors %}
            <div class="mt-2 text-sm text-red-600">
              {{ comment_form.content.errors }}
            </div>
            {% endif %}
          </div>
          <div class="flex justify-end">
            <button type="submit" 
                    class="bg-teal-600 hover:bg-teal-700 text-white font-semibold px-6 py-2.5 rounded-xl transition-colors shadow-sm">
              Додати коментар
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
  {% else %}
  <!-- Повідомлення для неавторизованих -->
  <div class="mb-10 bg-gray-50 rounded-2xl p-6 border border-gray-200 text-center">
    <p class="text-gray-600 mb-4">Щоб залишити коментар, потрібно увійти в систему</p>
    <a href="{% url 'accounts:login' %}?next={{ request.path }}"
       class="inline-block bg-teal-600 hover:bg-teal-700 text-white font-semibold px-6 py-2.5 rounded-xl transition-colors">
      Увійти
    </a>
  </div>
  {% endif %}

  <!-- Список коментарів -->
  <div class="space-y-6">
    {% if comments %}
    {% for comment in comments %}
    <div class="bg-white rounded-xl p-6 border border-gray-200 hover:shadow-md transition-shadow">
      <!-- ... контент коментаря ... -->
    </div>
    {% endfor %}
    {% else %}
    <div class="text-center py-12 bg-gray-50 rounded-xl border border-gray-200">
      <p class="text-gray-500 text-lg">Поки що немає коментарів. Будьте першим!</p>
    </div>
    {% endif %}
  </div>
</div>
```

### Оцінка: ✅ **10/10** - Ідеальна реалізація!

**Позитивні моменти:**
- ✅ Відмінний UX з fallback для аватарів
- ✅ Правильна обробка авторизації
- ✅ Красивий дизайн з градієнтами
- ✅ Responsive layout
- ✅ Обробка помилок форми
- ✅ Empty state для порожнього списку

---

## 5. Пагінація

### Рекомендований код для пагінації:

```html
<!-- Пагінація -->
{% if posts.has_other_pages %}
<div class="flex justify-center items-center gap-2 mt-12">
  {% if posts.has_previous %}
  <a href="?page=1{% if search_query %}&q={{ search_query }}{% endif %}{% if current_sort %}&sort={{ current_sort }}{% endif %}"
     class="px-4 py-2 rounded-lg bg-white border border-gray-300 hover:bg-gray-50 transition-colors">
    « Перша
  </a>
  <a href="?page={{ posts.previous_page_number }}{% if search_query %}&q={{ search_query }}{% endif %}{% if current_sort %}&sort={{ current_sort }}{% endif %}"
     class="px-4 py-2 rounded-lg bg-white border border-gray-300 hover:bg-gray-50 transition-colors">
    ‹ Попередня
  </a>
  {% endif %}

  <span class="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold">
    Сторінка {{ posts.number }} з {{ posts.paginator.num_pages }}
  </span>

  {% if posts.has_next %}
  <a href="?page={{ posts.next_page_number }}{% if search_query %}&q={{ search_query }}{% endif %}{% if current_sort %}&sort={{ current_sort }}{% endif %}"
     class="px-4 py-2 rounded-lg bg-white border border-gray-300 hover:bg-gray-50 transition-colors">
    Наступна ›
  </a>
  <a href="?page={{ posts.paginator.num_pages }}{% if search_query %}&q={{ search_query }}{% endif %}{% if current_sort %}&sort={{ current_sort }}{% endif %}"
     class="px-4 py-2 rounded-lg bg-white border border-gray-300 hover:bg-gray-50 transition-colors">
    Остання »
  </a>
  {% endif %}
</div>
{% endif %}
```

---

## 6. Форми з Tailwind CSS

### Приклад стилізації форми:

```html
<form method="post" enctype="multipart/form-data" class="space-y-6">
  {% csrf_token %}
  
  <!-- Заголовок -->
  <div>
    <label for="{{ form.title.id_for_label }}" class="block text-sm font-medium text-gray-700 mb-2">
      {{ form.title.label }}
    </label>
    {{ form.title }}
    {% if form.title.errors %}
    <p class="mt-2 text-sm text-red-600">{{ form.title.errors.0 }}</p>
    {% endif %}
  </div>

  <!-- Категорія -->
  <div>
    <label for="{{ form.category.id_for_label }}" class="block text-sm font-medium text-gray-700 mb-2">
      {{ form.category.label }}
    </label>
    {{ form.category }}
    {% if form.category.errors %}
    <p class="mt-2 text-sm text-red-600">{{ form.category.errors.0 }}</p>
    {% endif %}
  </div>

  <!-- Зображення -->
  <div>
    <label for="{{ form.image.id_for_label }}" class="block text-sm font-medium text-gray-700 mb-2">
      {{ form.image.label }}
    </label>
    {{ form.image }}
    {% if form.image.help_text %}
    <p class="mt-1 text-sm text-gray-500">{{ form.image.help_text }}</p>
    {% endif %}
    {% if form.image.errors %}
    <p class="mt-2 text-sm text-red-600">{{ form.image.errors.0 }}</p>
    {% endif %}
  </div>

  <!-- Контент -->
  <div>
    <label for="{{ form.content.id_for_label }}" class="block text-sm font-medium text-gray-700 mb-2">
      {{ form.content.label }}
    </label>
    {{ form.content }}
    {% if form.content.errors %}
    <p class="mt-2 text-sm text-red-600">{{ form.content.errors.0 }}</p>
    {% endif %}
  </div>

  <!-- Кнопки -->
  <div class="flex gap-4">
    <button type="submit" 
            class="bg-teal-600 hover:bg-teal-700 text-white font-semibold px-6 py-3 rounded-lg transition-colors">
      {% if is_edit %}Оновити пост{% else %}Створити пост{% endif %}
    </button>
    <a href="{% url 'main:post_list' %}"
       class="bg-gray-200 hover:bg-gray-300 text-gray-700 font-semibold px-6 py-3 rounded-lg transition-colors">
      Скасувати
    </a>
  </div>
</form>
```

---

## 7. Повідомлення (Messages Framework)

### Рекомендований код для відображення повідомлень:

```html
<!-- messages.html (include) -->
{% if messages %}
<div class="fixed top-4 right-4 z-50 space-y-2">
  {% for message in messages %}
  <div class="{% if message.tags == 'success' %}bg-green-500{% elif message.tags == 'error' %}bg-red-500{% elif message.tags == 'warning' %}bg-yellow-500{% else %}bg-blue-500{% endif %} 
              text-white px-6 py-4 rounded-lg shadow-lg flex items-center gap-3 animate-slide-in">
    <span class="text-xl">
      {% if message.tags == 'success' %}✓{% elif message.tags == 'error' %}✗{% elif message.tags == 'warning' %}⚠{% else %}ℹ{% endif %}
    </span>
    <span>{{ message }}</span>
    <button onclick="this.parentElement.remove()" class="ml-4 text-white hover:text-gray-200">
      ✕
    </button>
  </div>
  {% endfor %}
</div>

<style>
@keyframes slide-in {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}
.animate-slide-in {
  animation: slide-in 0.3s ease-out;
}
</style>
{% endif %}
```

---

## 8. Responsive дизайн

### Приклад responsive grid:

```html
<!-- Сітка постів -->
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
  {% for post in posts %}
  <article class="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-xl transition-shadow">
    {% if post.image %}
    <img src="{{ post.image.url }}" alt="{{ post.title }}" 
         class="w-full h-48 object-cover">
    {% endif %}
    <div class="p-6">
      <h2 class="text-xl font-bold text-gray-800 mb-2 hover:text-teal-600 transition-colors">
        <a href="{{ post.get_absolute_url }}">{{ post.title }}</a>
      </h2>
      <p class="text-gray-600 mb-4">{{ post.content|truncatewords:20|safe }}</p>
      <div class="flex items-center justify-between text-sm text-gray-500">
        <span>{{ post.author.username }}</span>
        <span>{{ post.created_at|date:"d.m.Y" }}</span>
      </div>
    </div>
  </article>
  {% endfor %}
</div>
```

---

## Загальні рекомендації для шаблонів

### 1. **Використовуйте компоненти**
Створюйте багаторазові компоненти (includes) для повторюваних елементів:
```html
{% include 'components/post_card.html' with post=post %}
```

### 2. **Оптимізуйте зображення**
```html
<img src="{{ post.image.url }}" 
     alt="{{ post.title }}"
     loading="lazy"
     class="w-full h-48 object-cover">
```

### 3. **Додавайте accessibility**
```html
<button aria-label="Закрити" class="...">✕</button>
<img src="..." alt="Опис зображення">
```

### 4. **Використовуйте semantic HTML**
```html
<article>
  <header>
    <h1>{{ post.title }}</h1>
  </header>
  <main>
    {{ post.content }}
  </main>
  <footer>
    <time datetime="{{ post.created_at|date:'Y-m-d' }}">
      {{ post.created_at|date:"d.m.Y" }}
    </time>
  </footer>
</article>
```

### 5. **Додавайте мета-теги**
```html
{% block meta %}
<meta name="description" content="{{ post.content|truncatewords:30|striptags }}">
<meta property="og:title" content="{{ post.title }}">
<meta property="og:image" content="{{ post.image.url }}">
{% endblock %}
```

---

## Підсумок по шаблонам

| Аспект | Оцінка | Коментар |
|--------|--------|----------|
| Структура | 10/10 | Відмінно організовано |
| Дизайн | 9/10 | Сучасний, красивий |
| Tailwind CSS | 9/10 | Професійне використання |
| Custom Tags | 10/10 | Корисні фільтри |
| Компоненти | 9/10 | Добре структуровані |
| Responsive | 9/10 | Mobile-friendly |
| Accessibility | 7/10 | Можна покращити |

**Загальна оцінка шаблонів: 9/10** - Відмінно!

Студент створив професійний, сучасний інтерфейс з відмінним UX/UI дизайном.
