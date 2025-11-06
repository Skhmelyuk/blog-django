from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
	help = "Швидке створення суперкористувача"

	def add_arguments(self, parser):
		parser.add_argument(
			'--username',
			type=str,
			default='admin',
			help='Ім\'я користувача'
		)
		parser.add_argument(
			'--password',
			type=str,
			default='admin',
			help='Пароль'
		)
		parser.add_argument(
			'--email',
			type=str,
			default='admin@example.com',
			help='Email адреса'
		)

	def handle(self, *args, **options):
		username = options['username']
		password = options['password']
		email = options['email']

		# Перевіряємо чи існує користувач
		if User.objects.filter(username=username).exists():
			self.stdout.write(self.style.WARNING(f"⚠ Користувач '{username}' вже існує"))
			
			# Пропонуємо оновити пароль
			user = User.objects.get(username=username)
			user.set_password(password)
			user.save()
			self.stdout.write(self.style.SUCCESS(f"✓ Пароль оновлено для '{username}'"))
		else:
			# Створюємо нового суперкористувача
			user = User.objects.create_superuser(
				username=username,
				email=email,
				password=password
			)
			self.stdout.write(self.style.SUCCESS(f"✓ Створено суперкористувача: {username}"))
		
		self.stdout.write("\n📋 Дані для входу:")
		self.stdout.write(f"  Username: {username}")
		self.stdout.write(f"  Password: {password}")
		self.stdout.write(f"  Email: {email}")
		self.stdout.write(f"\n🔗 Адмін панель: http://127.0.0.1:8000/admin/")

# python manage.py create_admin_user
# python manage.py create_admin_user --username superadmin --password mypass123
