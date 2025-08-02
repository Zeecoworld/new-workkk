from fme.models.user import User
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Create super Administrator"

    def add_arguments(self, parser):
        # Add a positional argument for the email
        parser.add_argument('email', type=str, help='Email address for the super administrator')

    def handle(self, *args, **options):
        # Access the email from options, not args
        email = options['email']
        payload = {
            'is_superuser': True,
            'role': User.Role.ADMIN,
            'status': User.Status.ACTIVE,
            'first_name': 'Admin',
            'last_name': 'Admin'
        }
        try:
            User.objects.create_superuser(
                username=email.split('@')[0],
                email=email,
                password='pa55w0rd',
                **payload
            )
            self.stdout.write(self.style.SUCCESS(f'Super Administrator successfully created for {email}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error creating super administrator: {str(e)}'))
