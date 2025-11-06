from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.contrib.auth.models import User
from main.models import Category, Post
from random import choice, randint
from datetime import timedelta
from django.utils import timezone
from unidecode import unidecode


POST_TITLES = [
	"Як почати вивчати Python",
	"Топ 10 фреймворків для веб-розробки",
	"Django для початківців",
	"Оптимізація баз даних",
	"REST API: найкращі практики",
	"Тестування в Django",
	"Безпека веб-додатків",
	"Масштабування Django проектів",
	"Docker для розробників",
	"Git: команди які потрібно знати",
	"Асинхронне програмування в Python",
	"Кешування в Django",
]

CATEGORIES = [
	"Програмування",
	"Веб-розробка",
	"Бази даних",
	"DevOps",
]

CONTENTS = [
	"Python - це потужна мова програмування, яка широко використовується для веб-розробки, аналізу даних та автоматизації. У цій статті ми розглянемо основні концепції та як почати вивчати цю мову.",
	"Існує багато фреймворків для веб-розробки. У цій статті ми порівняємо найпопулярніші з них та допоможемо вам вибрати найкращий для вашого проекту.",
	"Django - це один з найпопулярніших веб-фреймворків для Python. Він надає все необхідне для розробки масштабованих веб-додатків.",
	"Оптимізація баз даних - це критично важливо для продуктивності вашого додатку. У цій статті ми розглянемо основні техніки оптимізації.",
	"REST API - це стандартний спосіб побудови веб-сервісів. Дізнайтеся про найкращі практики розробки REST API.",
	"Тестування - це невід'ємна частина розробки. Дізнайтеся як писати якісні тести для вашого Django проекту.",
	"Безпека - це найважливіше при розробці веб-додатків. Ми розглянемо основні вразливості та як їх запобігти.",
	"Коли ваш проект зростає, вам потрібно масштабувати його. Дізнайтеся про стратегії масштабування Django.",
	"Docker дозволяє вам упакувати ваш додаток та його залежності в контейнер. Це робить розгортання набагато простішим.",
	"Git - це система контролю версій, яка є стандартом в індустрії. Дізнайтеся про найважливіші команди.",
	"Асинхронне програмування дозволяє вам писати більш ефективний код. Дізнайтеся як це використовувати в Python.",
	"Кешування може значно поліпшити продуктивність вашого додатку. Дізнайтеся про різні стратегії кешування в Django.",
]


class Command(BaseCommand):
	help = "Створює тестові категорії та пости для блогу"

	def add_arguments(self, parser):
		parser.add_argument('--count', type=int, default=24, help='Кількість постів для створення')

	def handle(self, *args, **options):
		count = options['count']

		# Отримуємо або створюємо категорії
		category_objects = []
		for name in CATEGORIES:
			slug = slugify(unidecode(name))
			cat, created = Category.objects.get_or_create(
				slug=slug,
				defaults={'name': name},
			)
			category_objects.append(cat)
			if created:
				self.stdout.write(f"✓ Створена категорія: {name}")

		# Отримуємо або створюємо автора
		author, created = User.objects.get_or_create(
			username='admin',
			defaults={
				'email': 'admin@example.com',
				'first_name': 'Admin',
				'last_name': 'User',
				'is_staff': True,
				'is_superuser': True,
			}
		)
		if created:
			author.set_password('admin')
			author.save()
			self.stdout.write(f"✓ Створений користувач: {author.username}")

		# Створюємо пости
		created_posts = 0
		for i in range(count):
			title = choice(POST_TITLES)
			content = choice(CONTENTS)
			category = choice(category_objects)
			slug = slugify(unidecode(f"{title}-{randint(1, 10**6)}"))
			views = randint(0, 1000)
			
			# Генеруємо дату в минулому
			days_ago = randint(0, 30)
			created_at = timezone.now() - timedelta(days=days_ago)

			post, created = Post.objects.get_or_create(
				slug=slug,
				defaults={
					'title': title,
					'content': content,
					'category': category,
					'author': author,
					'views': views,
					'created_at': created_at,
				}
			)
			if created:
				created_posts += 1

		self.stdout.write(self.style.SUCCESS(
			f"✓ Успішно! Створено {created_posts} постів у {len(category_objects)} категоріях"
		))

# python manage.py seed_products --count 24