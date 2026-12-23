import json
import logging
import os
import sys
from uuid import uuid4
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.conf import settings
from django.test import Client

from core.models import ContactMessage


class ContactFailureHandler(logging.Handler):
    def __init__(self):
        super().__init__(logging.ERROR)
        self.failures = []

    def emit(self, record):
        self.failures.append(record.getMessage())


def main():
    smtp_backend = "django.core.mail.backends.smtp.EmailBackend"
    if settings.EMAIL_BACKEND != smtp_backend:
        print("Real SMTP backend is not configured in this process; no contact request was sent.")
        return 2

    marker = f"Contact flow SMTP check {uuid4().hex}"
    visitor_email = "check@example.com"
    handler = ContactFailureHandler()
    contact_logger = logging.getLogger("core.views")
    contact_logger.addHandler(handler)
    try:
        response = Client(HTTP_HOST="127.0.0.1").post(
            "/contact/",
            {
                "name": marker,
                "email": visitor_email,
                "message": "Real SMTP contact-flow verification.",
            },
        )
        try:
            result = response.json()
        except ValueError:
            result = {"ok": False, "message": "Contact endpoint did not return JSON."}
        print("JSON response:", json.dumps(result, ensure_ascii=True))
        print("Owner email result:", "sent" if result.get("email_sent") else "not sent")
        print("Logged exceptions:")
        if handler.failures:
            for failure in handler.failures:
                print(f"- {failure}")
        else:
            print("- none")
        return 0 if response.status_code == 200 and result.get("email_sent") else 1
    finally:
        contact_logger.removeHandler(handler)
        ContactMessage.objects.filter(
            name=marker,
            email=visitor_email,
            message="Real SMTP contact-flow verification.",
        ).delete()


if __name__ == "__main__":
    raise SystemExit(main())
