import getpass
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from core.email_utils import send_test_email, smtp_error_hint


class Command(BaseCommand):
    help = "Interactively configure Gmail SMTP credentials in .env and send a test email."

    def handle(self, *args, **options):
        self.stdout.write("Create a Gmail App Password:\n1. Google Account > Security\n2. Turn on 2-Step Verification\n3. Open App passwords\n4. Create one for Mail and copy the 16-character password.\n")
        address = input("Gmail address [divyasripilla7@gmail.com]: ").strip() or "divyasripilla7@gmail.com"
        entered_password = getpass.getpass("16-character Gmail App Password: ")
        password = "".join(entered_password.split()).strip("\"'")
        if not address:
            raise CommandError("Enter a Gmail address.")
        if len(password) != 16:
            raise CommandError(
                f"The App Password must contain 16 characters after spaces are removed; received {len(password)}. "
                "The input is hidden and is never displayed."
            )

        values = {
            "EMAIL_HOST_USER": address,
            "EMAIL_HOST_PASSWORD": password,
            "CONTACT_RECEIVER_EMAIL": address,
        }
        env_path = Path(settings.BASE_DIR) / ".env"
        existing = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
        updated = []
        written = set()
        for line in existing:
            key = line.partition("=")[0].strip()
            if key in values:
                if key not in written:
                    updated.append(f"{key}={values[key]}")
                    written.add(key)
            else:
                updated.append(line)
        updated.extend(f"{key}={value}" for key, value in values.items() if key not in written)
        env_path.write_text("\n".join(updated) + "\n", encoding="utf-8")

        settings.EMAIL_HOST_USER = address
        settings.EMAIL_HOST_PASSWORD = password
        settings.CONTACT_RECEIVER_EMAIL = address
        settings.DEFAULT_FROM_EMAIL = address
        settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
        settings.EMAIL_TIMEOUT = 15
        success, result = send_test_email()
        if success:
            self.stdout.write(self.style.SUCCESS(result))
        else:
            safe_result = result.replace(password, "[redacted]")
            hint = smtp_error_hint(safe_result)
            raise CommandError(f"SMTP error: {safe_result}\nHint: {hint}")
