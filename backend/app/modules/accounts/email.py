import logging
import smtplib
from email.message import EmailMessage
from typing import Protocol

from app.core.config import settings

logger = logging.getLogger("equicate.email")


class EmailSender(Protocol):
    def send_action_link(self, email: str, purpose: str, token: str) -> None: ...


class ConsoleEmailSender:
    def send_action_link(self, email: str, purpose: str, token: str) -> None:
        action = "verify-email" if purpose == "verify_email" else "reset-password"
        logger.info(
            "Development %s email for %s: %s/%s?token=%s",
            purpose,
            email,
            settings.app_base_url,
            action,
            token,
        )


class SMTPEmailSender:
    def send_action_link(self, email: str, purpose: str, token: str) -> None:
        if not settings.smtp_host:
            raise RuntimeError("SMTP_HOST must be configured outside development.")
        action = "verify-email" if purpose == "verify_email" else "reset-password"
        link = f"{settings.app_base_url}/{action}?token={token}"
        message = EmailMessage()
        message["Subject"] = (
            "Verify your Equicate account"
            if purpose == "verify_email"
            else "Reset your Equicate password"
        )
        message["From"] = settings.smtp_from
        message["To"] = email
        message.set_content(
            f"Use this secure, single-use link: {link}\n\n"
            "If you did not request this, ignore this email."
        )
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as client:
            client.starttls()
            if settings.smtp_username and settings.smtp_password:
                client.login(settings.smtp_username, settings.smtp_password)
            client.send_message(message)


email_sender: EmailSender = (
    ConsoleEmailSender() if settings.environment == "development" else SMTPEmailSender()
)
