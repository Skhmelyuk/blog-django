from django.core.management.base import BaseCommand
from main.models import Post
from random import randint


class Command(BaseCommand):
	help = "Оновлює статистику переглядів постів"

	def add_arguments(self, parser):
		parser.add_argument(
			'--reset',
			action='store_true',
			help='Скинути всі перегляди до 0'
		)
		parser.add_argument(
			'--randomize',
			action='store_true',
			help='Встановити випадкову кількість переглядів (0-1000)'
		)
		parser.add_argument(
			'--increment',
			type=int,
			default=None,
			help='Збільшити кількість переглядів на вказане число'
		)

	def handle(self, *args, **options):
		posts = Post.objects.all()
		count = posts.count()

		if options['reset']:
			posts.update(views=0)
			self.stdout.write(self.style.SUCCESS(f"✓ Скинуто перегляди для {count} постів"))
		
		elif options['randomize']:
			for post in posts:
				post.views = randint(0, 1000)
				post.save()
			self.stdout.write(self.style.SUCCESS(f"✓ Встановлено випадкові перегляди для {count} постів"))
		
		elif options['increment'] is not None:
			increment = options['increment']
			for post in posts:
				post.views += increment
				post.save()
			self.stdout.write(self.style.SUCCESS(f"✓ Збільшено перегляди на {increment} для {count} постів"))
		
		else:
			# Показуємо статистику
			total_views = sum(post.views for post in posts)
			avg_views = total_views / count if count > 0 else 0
			most_viewed = posts.order_by('-views').first()
			
			self.stdout.write(self.style.SUCCESS("📊 Статистика переглядів:"))
			self.stdout.write(f"  Всього постів: {count}")
			self.stdout.write(f"  Всього переглядів: {total_views}")
			self.stdout.write(f"  Середня кількість: {avg_views:.1f}")
			if most_viewed:
				self.stdout.write(f"  Найпопулярніший: {most_viewed.title} ({most_viewed.views} переглядів)")

# python manage.py update_post_views
# python manage.py update_post_views --reset
# python manage.py update_post_views --randomize
# python manage.py update_post_views --increment 100
