from django.core.management.base import BaseCommand
from django.utils import timezone
from main.models import Post


class Command(BaseCommand):
	help = "Публікує заплановані пости (потребує додавання поля publish_date до моделі)"

	def add_arguments(self, parser):
		parser.add_argument(
			'--dry-run',
			action='store_true',
			help='Показати які пости будуть опубліковані без фактичної публікації'
		)

	def handle(self, *args, **options):
		dry_run = options['dry_run']
		
		# Примітка: Ця команда потребує додавання полів до моделі Post:
		# is_published = models.BooleanField(default=False)
		# publish_date = models.DateTimeField(null=True, blank=True)
		
		# Перевіряємо чи є поля в моделі
		if not hasattr(Post, 'is_published'):
			self.stdout.write(self.style.WARNING(
				"⚠ Для роботи цієї команди потрібно додати поля до моделі Post:\n"
				"  is_published = models.BooleanField(default=False)\n"
				"  publish_date = models.DateTimeField(null=True, blank=True)\n"
			))
			return
		
		now = timezone.now()
		
		# Знаходимо пости готові до публікації
		posts_to_publish = Post.objects.filter(
			is_published=False,
			publish_date__lte=now
		)
		
		count = posts_to_publish.count()
		
		if count == 0:
			self.stdout.write(self.style.SUCCESS("✓ Немає постів для публікації"))
			return
		
		if dry_run:
			self.stdout.write(self.style.WARNING(f"[DRY RUN] Буде опубліковано {count} постів:"))
			for post in posts_to_publish:
				self.stdout.write(f"  - {post.title} (заплановано на: {post.publish_date})")
		else:
			posts_to_publish.update(is_published=True)
			self.stdout.write(self.style.SUCCESS(f"✓ Опубліковано {count} постів"))
			for post in posts_to_publish:
				self.stdout.write(f"  ✓ {post.title}")

# python manage.py publish_scheduled_posts
# python manage.py publish_scheduled_posts --dry-run
