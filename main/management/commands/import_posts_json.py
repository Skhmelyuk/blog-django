import json
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import Post, Category
from django.utils.text import slugify
from unidecode import unidecode

class Command(BaseCommand):
    help = 'Завантажити пості з JSON файлу'

    def add_arguments(self, parser):
        parser.add_argument(
            'json_file',
            type=str,
            help='Шлях до JSON файлу'
        )

    def _generate_unique_slug(self, base_slug):
        """Генерує унікальний slug, додаючи число якщо потрібно"""
        slug = base_slug
        counter = 1
        while Post.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def handle(self, *args, **options):
        json_file = options['json_file']
        posts_to_create = []
        created_count = 0
        skipped_count = 0

        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            for item in data:
                try:
                    category = Category.objects.get(name=item['category_name'])
                    author = User.objects.get(username=item['author_username'])
                    
                    # Генеруємо базовий slug з транслітерацією
                    base_slug = slugify(unidecode(item['title']))
                    
                    # Перевіряємо, чи slug вже існує, і генеруємо унікальний
                    if not base_slug:
                        self.stdout.write(
                            self.style.WARNING(f"Пост '{item['title']}': не вдалося створити slug")
                        )
                        skipped_count += 1
                        continue
                    
                    unique_slug = self._generate_unique_slug(base_slug)
                    
                    post = Post(
                        title=item['title'],
                        content=item['content'],
                        category=category,
                        author=author,
                        slug=unique_slug
                    )
                    posts_to_create.append(post)
                    
                except (Category.DoesNotExist, User.DoesNotExist) as e:
                    self.stdout.write(
                        self.style.WARNING(f"Помилка для поста '{item['title']}': {str(e)}")
                    )
                    skipped_count += 1

            if posts_to_create:
                created_posts = Post.objects.bulk_create(
                    posts_to_create,
                    batch_size=1000
                )
                created_count = len(created_posts)
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Успішно створено {created_count} постів'
                    )
                )
            
            if skipped_count > 0:
                self.stdout.write(
                    self.style.WARNING(f'⚠ Пропущено {skipped_count} постів')
                )

        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(f'Файл "{json_file}" не знайдено')
            )
        except json.JSONDecodeError:
            self.stdout.write(
                self.style.ERROR('Невірний формат JSON')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Помилка: {str(e)}')
            )

# python manage.py import_posts_json --json_file path/to/your/file.json
