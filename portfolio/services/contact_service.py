import logging
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def submit_contact_message(form):
    """Persist a validated contact message and attempt email notification safely."""
    contact_obj = form.save()

    try:
        send_mail(
            subject=f'Pesan baru dari {contact_obj.name}',
            message=contact_obj.message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'webmaster@localhost'),
            recipient_list=[getattr(settings, 'CONTACT_NOTIFY_EMAIL', 'admin@localhost')],
            fail_silently=False,
        )
    except Exception as exc:
        logger.warning('Contact email notification failed for message_id=%s: %s', contact_obj.pk, exc)

    return contact_obj
