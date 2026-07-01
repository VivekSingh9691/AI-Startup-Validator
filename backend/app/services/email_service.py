"""Transactional email service for verification."""

import asyncio
import smtplib
from email.message import EmailMessage

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class EmailService:
    """Send verification and notification emails via SMTP."""

    async def send_verification_email(self, to_email: str, full_name: str, verify_url: str) -> bool:
        subject = "Verify your AI Startup Validator account"
        body = f"""Hi {full_name},

Welcome to AI Startup Validator! Please verify your email address by clicking the link below:

{verify_url}

This link expires in {settings.email_verification_expire_hours} hours.

If you did not create an account, you can ignore this email.
"""
        html = f"""
        <p>Hi {full_name},</p>
        <p>Welcome to <strong>AI Startup Validator</strong>!</p>
        <p><a href="{verify_url}">Click here to verify your email</a></p>
        <p>This link expires in {settings.email_verification_expire_hours} hours.</p>
        """
        return await self._send(to_email, subject, body, html)

    async def _send(self, to_email: str, subject: str, text: str, html: str) -> bool:
        if not settings.smtp_configured:
            logger.info("SMTP not configured — email to %s skipped.", to_email)
            if settings.debug:
                # Extract link from body for easy local testing when SMTP is enabled later
                for line in text.splitlines():
                    if line.startswith("http"):
                        logger.info("Dev verification URL: %s", line.strip())
                        break
            return False

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = settings.smtp_from
        message["To"] = to_email
        message.set_content(text)
        message.add_alternative(html, subtype="html")

        try:
            await asyncio.to_thread(self._send_sync, message)
            return True
        except Exception as exc:
            logger.error("Failed to send email to %s: %s", to_email, exc)
            return False

    def _send_sync(self, message: EmailMessage) -> None:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30) as server:
            if settings.smtp_tls:
                server.starttls()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(message)
