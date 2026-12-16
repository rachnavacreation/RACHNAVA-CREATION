"""
RACHNAVA CREATION — Celery Tasks
Async email sending for contact form
"""

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=600,
    retry_kwargs={'max_retries': 3},
    name='rachnaVA.tasks.send_contact_email'
)
def send_contact_email(self, subject, message, recipient_list, from_email=None):
    """
    Send contact form email asynchronously.
    
    Args:
        subject: Email subject line
        message: Email body text
        recipient_list: List of recipient email addresses
        from_email: Optional sender email (uses DEFAULT_FROM_EMAIL if not provided)
    
    Returns:
        dict: Result status
    """
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email or settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        logger.info('Contact email sent successfully', extra={
            'subject': subject,
            'recipients': recipient_list,
        })
        return {'status': 'sent', 'recipients': len(recipient_list)}
    except Exception as e:
        logger.exception('Failed to send contact email', extra={
            'subject': subject,
            'error': str(e),
        })
        # Re-raise to trigger Celery retry
        raise self.retry(exc=e)