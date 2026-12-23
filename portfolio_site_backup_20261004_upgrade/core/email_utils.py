from django.conf import settings
from django.core.mail import EmailMessage


def send_test_email():
    recipient = settings.CONTACT_RECEIVER_EMAIL
    if not recipient:
        return False, "CONTACT_RECEIVER_EMAIL is not set."
    if settings.EMAIL_BACKEND != "django.core.mail.backends.smtp.EmailBackend":
        return False, "SMTP is not configured. Run python manage.py setup_email first."
    try:
        sent_count = EmailMessage(
            subject="Portfolio SMTP test",
            body="Your Django portfolio email configuration is working.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient],
        ).send(fail_silently=False)
        if sent_count < 1:
            return False, "The SMTP backend did not send the test email."
        return True, "Test email sent successfully."
    except Exception as error:
        message = str(error)
        if settings.EMAIL_HOST_PASSWORD:
            message = message.replace(settings.EMAIL_HOST_PASSWORD, "[redacted]")
        return False, message


def smtp_error_hint(error):
    message = str(error).lower()
    if "535" in message or "badcredentials" in message or "username and password not accepted" in message:
        return "Create a fresh Gmail App Password and make sure 2-Step Verification is enabled."
    if any(term in message for term in ("timeout", "timed out", "network", "connection", "socket", "getaddrinfo")):
        return "Check firewall, VPN, or college Wi-Fi restrictions on port 587; try a mobile hotspot."
    return "Use a Gmail App Password and make sure 2-Step Verification is enabled."
