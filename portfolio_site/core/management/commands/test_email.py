from django.core.management.base import BaseCommand, CommandError

from core.email_utils import send_test_email, smtp_error_hint


class Command(BaseCommand):
    help = "Send a test email using the configured SMTP settings."

    def handle(self, *args, **options):
        success, result = send_test_email()
        if success:
            self.stdout.write(self.style.SUCCESS(result))
            return
        raise CommandError(f"SMTP error: {result}\nHint: {smtp_error_hint(result)}")
