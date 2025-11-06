from django.core.management.base import BaseCommand
from main.models import Post, Category
import json
import csv
from datetime import datetime


class Command(BaseCommand):
	help = "Експортує пости в різних форматах"

	def add_arguments(self, parser):
		parser.add_argument(
			'--format',
			type=str,
			default='json',
			choices=['json', 'csv', 'txt'],
			help='Формат експорту'
		)
		parser.add_argument(
			'--output',
			type=str,
			default=None,
			help='Назва файлу для експорту'
		)
		parser.add_argument(
			'--category',
			type=str,
			default=None,
			help='Експортувати тільки пости з вказаної категорії (slug)'
		)

	def handle(self, *args, **options):
		export_format = options['format']
		category_slug = options['category']
		
		# Фільтруємо пости
		posts = Post.objects.all().select_related('category', 'author')
		
		if category_slug:
			posts = posts.filter(category__slug=category_slug)
		
		# Генеруємо ім'я файлу
		if options['output']:
			output_file = options['output']
		else:
			timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
			output_file = f'posts_export_{timestamp}.{export_format}'
		
		# Експортуємо в залежності від формату
		if export_format == 'json':
			self._export_json(posts, output_file)
		elif export_format == 'csv':
			self._export_csv(posts, output_file)
		elif export_format == 'txt':
			self._export_txt(posts, output_file)
		
		self.stdout.write(self.style.SUCCESS(f"✓ Експортовано {posts.count()} постів у {output_file}"))

	def _export_json(self, posts, filename):
		data = []
		for post in posts:
			data.append({
				'id': post.id,
				'title': post.title,
				'slug': post.slug,
				'content': post.content,
				'category': post.category.name,
				'author': post.author.username,
				'views': post.views,
				'created_at': post.created_at.isoformat(),
				'updated_at': post.updated_at.isoformat(),
			})
		
		with open(filename, 'w', encoding='utf-8') as f:
			json.dump(data, f, ensure_ascii=False, indent=2)

	def _export_csv(self, posts, filename):
		with open(filename, 'w', encoding='utf-8', newline='') as f:
			writer = csv.writer(f)
			writer.writerow(['ID', 'Title', 'Slug', 'Category', 'Author', 'Views', 'Created', 'Content'])
			
			for post in posts:
				writer.writerow([
					post.id,
					post.title,
					post.slug,
					post.category.name,
					post.author.username,
					post.views,
					post.created_at.strftime('%Y-%m-%d %H:%M'),
					post.content[:100] + '...' if len(post.content) > 100 else post.content
				])

	def _export_txt(self, posts, filename):
		with open(filename, 'w', encoding='utf-8') as f:
			for post in posts:
				f.write(f"{'='*80}\n")
				f.write(f"ID: {post.id}\n")
				f.write(f"Title: {post.title}\n")
				f.write(f"Category: {post.category.name}\n")
				f.write(f"Author: {post.author.username}\n")
				f.write(f"Views: {post.views}\n")
				f.write(f"Created: {post.created_at.strftime('%Y-%m-%d %H:%M')}\n")
				f.write(f"{'-'*80}\n")
				f.write(f"{post.content}\n")
				f.write(f"{'='*80}\n\n")

# python manage.py export_posts
# python manage.py export_posts --format csv --output my_posts.csv
# python manage.py export_posts --format json --category programuvannya
