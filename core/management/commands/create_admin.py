"""
Management command: create_admin
Usage:
    python manage.py create_admin
    python manage.py create_admin --send-email

Creates the carlos_admin superuser account and optionally sends the
password-set invitation email to carlos.nyaruwata@outlook.com.
If no email is configured, it prints the direct set-password URL.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.conf import settings
from django.core.mail import send_mail
import secrets


class Command(BaseCommand):
    help = 'Create admin account and send invitation email to carlos.nyaruwata@outlook.com'

    def add_arguments(self, parser):
        parser.add_argument('--send-email', action='store_true',
                            help='Send the password-set invitation email')
        parser.add_argument('--password', type=str, default=None,
                            help='Set a specific password (skips email flow)')

    def handle(self, *args, **options):
        from core.models import AdminInvitation, UserProfile

        admin_email = getattr(settings, 'ADMIN_EMAIL', 'carlos.nyaruwata@outlook.com')

        if options['password']:
            # Direct password set
            user, created = User.objects.get_or_create(
                email=admin_email,
                defaults={'username': 'carlos_admin', 'is_staff': True, 'is_superuser': True}
            )
            user.username = 'carlos_admin'
            user.is_staff = True
            user.is_superuser = True
            user.set_password(options['password'])
            user.save()
            UserProfile.objects.get_or_create(user=user)
            verb = 'Created' if created else 'Updated'
            self.stdout.write(self.style.SUCCESS(
                f'{verb} admin account: username=carlos_admin, email={admin_email}'
            ))
            return

        # Invitation token flow
        AdminInvitation.objects.filter(email=admin_email, used=False).delete()
        token = secrets.token_urlsafe(48)
        AdminInvitation.objects.create(email=admin_email, token=token)

        url = f'http://127.0.0.1:8000/admin-setup/set-password/{token}/'

        self.stdout.write(f'\nAdmin invitation created for: {admin_email}')
        self.stdout.write(f'Set-password URL: {url}\n')

        if options['send_email']:
            subject = 'PhishSIM — Set Your Admin Password'
            body = (
                f'Hello Carlos,\n\n'
                f'You have been designated as the administrator of PhishSIM.\n\n'
                f'Click the link below to set your password:\n\n  {url}\n\n'
                f'This link is valid for 48 hours.\n\n— PhishSIM System'
            )
            try:
                send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [admin_email])
                self.stdout.write(self.style.SUCCESS(f'Email sent to {admin_email}'))
            except Exception as e:
                self.stdout.write(self.style.WARNING(
                    f'Email sending failed: {e}\n'
                    f'Use the URL above directly in your browser.'
                ))
        else:
            self.stdout.write(self.style.WARNING(
                'Email not sent (use --send-email flag to send).\n'
                'Open the URL above in your browser to set the admin password.'
            ))
