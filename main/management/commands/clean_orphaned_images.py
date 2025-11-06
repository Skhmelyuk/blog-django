from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import Post
import os


class Command(BaseCommand):
	help = "Видаляє зображення, які не прив'язані до жодного поста"

	def add_arguments(self, parser):
		parser.add_argument(
			'--dry-run',
			action='store_true',
			help='Показати які файли будуть видалені без фактичного видалення'
		)

	def handle(self, *args, **options):
		dry_run = options['dry_run']
		
		# Шлях до папки з зображеннями
		media_root = settings.MEDIA_ROOT
		images_path = os.path.join(media_root, 'post_images')
		
		if not os.path.exists(images_path):
			self.stdout.write(self.style.WARNING("⚠ Папка з зображеннями не існує"))
			return
		
		# Отримуємо всі зображення з бази даних
		db_images = set()
		for post in Post.objects.exclude(image=''):
			if post.image:
				db_images.add(os.path.basename(post.image.name))
		
		# Знаходимо всі файли в папці
		orphaned_files = []
		total_size = 0
		
		for root, dirs, files in os.walk(images_path):
			for filename in files:
				if filename not in db_images and not filename.startswith('.'):
					file_path = os.path.join(root, filename)
					file_size = os.path.getsize(file_path)
					orphaned_files.append((file_path, file_size))
					total_size += file_size
		
		if not orphaned_files:
			self.stdout.write(self.style.SUCCESS("✓ Немає зайвих зображень"))
			return
		
		# Виводимо результати
		total_size_mb = total_size / (1024 * 1024)
		
		if dry_run:
			self.stdout.write(self.style.WARNING(
				f"[DRY RUN] Знайдено {len(orphaned_files)} зайвих файлів ({total_size_mb:.2f} MB):"
			))
			for file_path, size in orphaned_files[:10]:
				size_kb = size / 1024
				self.stdout.write(f"  - {os.path.basename(file_path)} ({size_kb:.1f} KB)")
			if len(orphaned_files) > 10:
				self.stdout.write(f"  ... та ще {len(orphaned_files) - 10} файлів")
		else:
			# Видаляємо файли
			deleted_count = 0
			for file_path, size in orphaned_files:
				try:
					os.remove(file_path)
					deleted_count += 1
				except Exception as e:
					self.stdout.write(self.style.ERROR(f"✗ Помилка видалення {file_path}: {e}"))
			
			self.stdout.write(self.style.SUCCESS(
				f"✓ Видалено {deleted_count} файлів ({total_size_mb:.2f} MB)"
			))
			
			# Видаляємо порожні папки
			for root, dirs, files in os.walk(images_path, topdown=False):
				for dir_name in dirs:
					dir_path = os.path.join(root, dir_name)
					try:
						if not os.listdir(dir_path):
							os.rmdir(dir_path)
							self.stdout.write(f"  ✓ Видалено порожню папку: {dir_name}")
					except:
						pass

# python manage.py clean_orphaned_images --dry-run
# python manage.py clean_orphaned_images
