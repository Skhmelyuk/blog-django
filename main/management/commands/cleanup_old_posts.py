from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from main.models import Post


class Command(BaseCommand):
	help = "Видаляє пости старші за вказану кількість днів"

	def add_arguments(self, parser):
		parser.add_argument(
			'--days',
			type=int,
			default=365,
			help='Кількість днів (пости старші за цей термін будуть видалені)'
		)
		parser.add_argument(
			'--dry-run',
			action='store_true',
			help='Показати які пости будуть видалені без фактичного видалення'
		)

	def handle(self, *args, **options):
		days = options['days']
		dry_run = options['dry_run']
		
		cutoff_date = timezone.now() - timedelta(days=days)
		old_posts = Post.objects.filter(created_at__lt=cutoff_date)
		count = old_posts.count()

		if count == 0:
			self.stdout.write(self.style.SUCCESS(f"✓ Немає постів старших за {days} днів"))
			return

		if dry_run:
			self.stdout.write(self.style.WARNING(f"[DRY RUN] Буде видалено {count} постів:"))
			for post in old_posts[:10]:
				self.stdout.write(f"  - {post.title} (створено: {post.created_at.date()})")
			if count > 10:
				self.stdout.write(f"  ... та ще {count - 10} постів")
		else:
			old_posts.delete()
			self.stdout.write(self.style.SUCCESS(f"✓ Видалено {count} постів старших за {days} днів"))

# python manage.py cleanup_old_posts --days 365
# python manage.py cleanup_old_posts --days 30 --dry-run
