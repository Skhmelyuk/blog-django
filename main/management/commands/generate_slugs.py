from django.core.management.base import BaseCommand
from django.utils.text import slugify
from main.models import Post, Category
from unidecode import unidecode


class Command(BaseCommand):
	help = "Автоматично генерує slug для постів та категорій без них"

	def add_arguments(self, parser):
		parser.add_argument(
			'--regenerate',
			action='store_true',
			help='Регенерувати slug для всіх постів та категорій'
		)
		parser.add_argument(
			'--posts-only',
			action='store_true',
			help='Обробити тільки пости'
		)
		parser.add_argument(
			'--categories-only',
			action='store_true',
			help='Обробити тільки категорії'
		)

	def handle(self, *args, **options):
		regenerate = options['regenerate']
		posts_only = options['posts_only']
		categories_only = options['categories_only']
		
		posts_updated = 0
		categories_updated = 0

		# Обробка категорій
		if not posts_only:
			categories = Category.objects.all() if regenerate else Category.objects.filter(slug='')
			
			for category in categories:
				old_slug = category.slug
				base_slug = slugify(unidecode(category.name))
				slug = base_slug
				counter = 1
				
				# Перевіряємо унікальність
				while Category.objects.filter(slug=slug).exclude(id=category.id).exists():
					slug = f"{base_slug}-{counter}"
					counter += 1
				
				if slug != old_slug:
					category.slug = slug
					category.save()
					categories_updated += 1
					self.stdout.write(f"  ✓ Категорія: {category.name} → {slug}")

		# Обробка постів
		if not categories_only:
			posts = Post.objects.all() if regenerate else Post.objects.filter(slug='')
			
			for post in posts:
				old_slug = post.slug
				base_slug = slugify(unidecode(post.title))
				slug = base_slug
				counter = 1
				
				# Перевіряємо унікальність
				while Post.objects.filter(slug=slug).exclude(id=post.id).exists():
					slug = f"{base_slug}-{counter}"
					counter += 1
				
				if slug != old_slug:
					post.slug = slug
					post.save()
					posts_updated += 1
					if posts_updated <= 10:  # Показуємо тільки перші 10
						self.stdout.write(f"  ✓ Пост: {post.title[:50]} → {slug}")

		# Підсумок
		self.stdout.write(self.style.SUCCESS(f"\n✓ Оновлено slug:"))
		if not posts_only:
			self.stdout.write(f"  Категорій: {categories_updated}")
		if not categories_only:
			self.stdout.write(f"  Постів: {posts_updated}")

# python manage.py generate_slugs
# python manage.py generate_slugs --regenerate
# python manage.py generate_slugs --posts-only
# python manage.py generate_slugs --categories-only
