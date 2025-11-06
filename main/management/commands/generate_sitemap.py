from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import Post, Category
import os


class Command(BaseCommand):
	help = "Генерує sitemap.xml для SEO"

	def add_arguments(self, parser):
		parser.add_argument(
			'--output',
			type=str,
			default='sitemap.xml',
			help='Назва файлу для збереження sitemap'
		)

	def handle(self, *args, **options):
		output_file = options['output']
		
		# Створюємо XML
		xml_content = ['<?xml version="1.0" encoding="UTF-8"?>']
		xml_content.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
		
		# Додаємо головну сторінку
		xml_content.append('  <url>')
		xml_content.append('    <loc>http://example.com/</loc>')
		xml_content.append('    <changefreq>daily</changefreq>')
		xml_content.append('    <priority>1.0</priority>')
		xml_content.append('  </url>')
		
		# Додаємо категорії
		for category in Category.objects.all():
			xml_content.append('  <url>')
			xml_content.append(f'    <loc>http://example.com/{category.slug}</loc>')
			xml_content.append('    <changefreq>weekly</changefreq>')
			xml_content.append('    <priority>0.8</priority>')
			xml_content.append('  </url>')
		
		# Додаємо пости
		for post in Post.objects.all():
			xml_content.append('  <url>')
			xml_content.append(f'    <loc>http://example.com/{post.id}/{post.slug}</loc>')
			xml_content.append(f'    <lastmod>{post.updated_at.strftime("%Y-%m-%d")}</lastmod>')
			xml_content.append('    <changefreq>monthly</changefreq>')
			xml_content.append('    <priority>0.6</priority>')
			xml_content.append('  </url>')
		
		xml_content.append('</urlset>')
		
		# Зберігаємо файл
		output_path = os.path.join(settings.BASE_DIR, output_file)
		with open(output_path, 'w', encoding='utf-8') as f:
			f.write('\n'.join(xml_content))
		
		self.stdout.write(self.style.SUCCESS(f"✓ Sitemap створено: {output_path}"))
		self.stdout.write(f"  Категорій: {Category.objects.count()}")
		self.stdout.write(f"  Постів: {Post.objects.count()}")

# python manage.py generate_sitemap
# python manage.py generate_sitemap --output public/sitemap.xml
