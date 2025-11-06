from django.core.management.base import BaseCommand
from django.core import serializers
from main.models import Post, Category
from django.contrib.auth.models import User
from datetime import datetime
import json
import os


class Command(BaseCommand):
	help = "Створює резервну копію бази даних"

	def add_arguments(self, parser):
		parser.add_argument(
			'--output',
			type=str,
			default=None,
			help='Шлях до файлу для збереження backup'
		)
		parser.add_argument(
			'--format',
			type=str,
			default='json',
			choices=['json', 'xml'],
			help='Формат backup файлу'
		)

	def handle(self, *args, **options):
		output_format = options['format']
		
		# Генеруємо ім'я файлу з датою
		if options['output']:
			output_file = options['output']
		else:
			timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
			output_file = f'backup_{timestamp}.{output_format}'
		
		# Збираємо всі дані
		all_objects = list(Category.objects.all()) + \
		              list(Post.objects.all()) + \
		              list(User.objects.all())
		
		# Серіалізуємо дані
		serialized_data = serializers.serialize(output_format, all_objects, indent=2)
		
		# Зберігаємо у файл
		with open(output_file, 'w', encoding='utf-8') as f:
			f.write(serialized_data)
		
		file_size = os.path.getsize(output_file) / 1024  # KB
		
		self.stdout.write(self.style.SUCCESS(f"✓ Backup створено: {output_file}"))
		self.stdout.write(f"  Формат: {output_format.upper()}")
		self.stdout.write(f"  Розмір: {file_size:.2f} KB")
		self.stdout.write(f"  Категорій: {Category.objects.count()}")
		self.stdout.write(f"  Постів: {Post.objects.count()}")
		self.stdout.write(f"  Користувачів: {User.objects.count()}")

# python manage.py backup_database
# python manage.py backup_database --output backups/backup.json
# python manage.py backup_database --format xml
