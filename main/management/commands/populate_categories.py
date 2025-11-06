from django.core.management.base import BaseCommand
from django.utils.text import slugify
from main.models import Category
from unidecode import unidecode


STANDARD_CATEGORIES = [
	{"name": "Програмування", "description": "Статті про мови програмування та розробку"},
	{"name": "Веб-розробка", "description": "Все про створення веб-додатків"},
	{"name": "Бази даних", "description": "SQL, NoSQL та оптимізація баз даних"},
	{"name": "DevOps", "description": "Автоматизація та розгортання"},
	{"name": "Штучний інтелект", "description": "Machine Learning та AI"},
	{"name": "Мобільна розробка", "description": "iOS та Android додатки"},
	{"name": "Кібербезпека", "description": "Безпека та захист даних"},
	{"name": "Хмарні технології", "description": "AWS, Azure, Google Cloud"},
]


class Command(BaseCommand):
	help = "Створює стандартний набір категорій для блогу"

	def add_arguments(self, parser):
		parser.add_argument(
			'--clear',
			action='store_true',
			help='Видалити всі існуючі категорії перед створенням нових'
		)

	def handle(self, *args, **options):
		if options['clear']:
			deleted_count = Category.objects.all().count()
			Category.objects.all().delete()
			self.stdout.write(self.style.WARNING(f"⚠ Видалено {deleted_count} категорій"))
		
		created = 0
		skipped = 0
		
		for cat_data in STANDARD_CATEGORIES:
			slug = slugify(unidecode(cat_data['name']))
			
			category, created_new = Category.objects.get_or_create(
				slug=slug,
				defaults={'name': cat_data['name']}
			)
			
			if created_new:
				created += 1
				self.stdout.write(f"  ✓ Створено: {cat_data['name']}")
			else:
				skipped += 1
		
		self.stdout.write(self.style.SUCCESS(f"\n✓ Створено категорій: {created}"))
		if skipped > 0:
			self.stdout.write(f"  Пропущено (вже існують): {skipped}")

# python manage.py populate_categories
# python manage.py populate_categories --clear
