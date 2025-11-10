from email.message import EmailMessage
from aiosmtplib import SMTP, SMTPException

from core.config import settings


async def send_email(
    subject: str,
    recipient: str,
    body: str,
    sender: str = None,
):
    if sender is None:
        sender = settings.EMAIL_SMTP_USER

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    try:
        smtp = SMTP(
            hostname=settings.EMAIL_SMTP_HOST,
            port=settings.EMAIL_SMTP_PORT,
            start_tls=True,
            timeout=10,
        )
        await smtp.connect()
        await smtp.login(settings.EMAIL_SMTP_USER, settings.EMAIL_SMTP_PASSWORD)
        await smtp.send_message(message)
        await smtp.quit()
    except SMTPException as e:
        # Log error or handle accordingly
        print(f"Failed to send email to {recipient}: {str(e)}")
