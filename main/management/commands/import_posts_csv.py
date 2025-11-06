import csv
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import Post, Category
from django.utils.text import slugify
from unidecode import unidecode

class Command(BaseCommand):
    help = 'Завантажити пости з CSV файлу'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_file',
            type=str,
            help='Шлях до CSV файлу'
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
        csv_file = options['csv_file']
        posts_to_create = []
        skipped_count = 0

        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        # Отримати категорію
                        category = Category.objects.get(name=row['category_name'])
                        
                        # Отримати автора
                        author = User.objects.get(username=row['author_username'])
                        
                        # Генеруємо базовий slug з транслітерацією
                        base_slug = slugify(unidecode(row['title']))
                        
                        # Перевіряємо, чи slug вже існує, і генеруємо унікальний
                        if not base_slug:
                            self.stdout.write(
                                self.style.WARNING(
                                    f"Рядок {row_num}: не вдалося створити slug для '{row['title']}'"
                                )
                            )
                            skipped_count += 1
                            continue
                        
                        unique_slug = self._generate_unique_slug(base_slug)
                        
                        # Створити пост
                        post = Post(
                            title=row['title'],
                            content=row['content'],
                            category=category,
                            author=author,
                            slug=unique_slug,
                            image=row.get('image_url', '')
                        )
                        posts_to_create.append(post)
                        
                    except Category.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(
                                f"Рядок {row_num}: Категорія '{row['category_name']}' не знайдена"
                            )
                        )
                        skipped_count += 1
                    except User.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(
                                f"Рядок {row_num}: Користувач '{row['author_username']}' не знайдений"
                            )
                        )
                        skipped_count += 1

            # Масове створення постів
            if posts_to_create:
                created_posts = Post.objects.bulk_create(
                    posts_to_create,
                    batch_size=1000
                )
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Успішно створено {len(created_posts)} постів'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING('Немає постів для завантаження')
                )
            
            if skipped_count > 0:
                self.stdout.write(
                    self.style.WARNING(f'⚠ Пропущено {skipped_count} постів')
                )

        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(f'Файл "{csv_file}" не знайдено')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Помилка: {str(e)}')
            )

# python manage.py import_posts_csv --csv_file path/to/your/file.csv
