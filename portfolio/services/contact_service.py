import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils import timezone
from django.utils.html import escape

from portfolio.models import Profile

logger = logging.getLogger(__name__)


def _resolve_notify_recipients() -> list[str]:
    """Resolve destination email(s) from CONTACT_NOTIFY_EMAIL or fallback to Profile.email."""
    raw = getattr(settings, 'CONTACT_NOTIFY_EMAIL', '') or ''
    if isinstance(raw, str):
        candidates = [part.strip() for part in raw.split(',') if part.strip()]
    else:
        candidates = [str(part).strip() for part in raw if str(part).strip()]

    if not candidates:
        profile_email = Profile.objects.values_list('email', flat=True).first()
        if profile_email and profile_email.strip():
            candidates = [profile_email.strip()]

    # Deduplicate preserving order
    seen: set[str] = set()
    recipients: list[str] = []
    for addr in candidates:
        lower = addr.lower()
        if lower not in seen:
            seen.add(lower)
            recipients.append(addr)
    return recipients


def submit_contact_message(form):
    """Persist contact message to Admin DB and send formatted HTML+Text email with Reply-To."""
    contact_obj = form.save()
    recipients = _resolve_notify_recipients()

    if not recipients:
        contact_obj.email_notified = False
        contact_obj.notification_error = 'Email tujuan notifikasi belum dikonfigurasi.'
        contact_obj.save(update_fields=['email_notified', 'notification_error'])
        logger.warning('Contact notification skipped for message_id=%s: no recipient email configured.', contact_obj.pk)
        return contact_obj

    sender_name = contact_obj.name.strip()
    sender_email = contact_obj.email.strip()
    subject_line = contact_obj.subject.strip() or 'Pesan Baru dari Portofolio'
    email_subject = f'[Portofolio] {subject_line} — dari {sender_name}'
    timestamp_str = timezone.localtime(contact_obj.created_at).strftime('%d %b %Y, %H:%M %Z')

    text_body = (
        f'Pesan baru diterima dari formulir kontak portofolio:\n\n'
        f'Nama     : {sender_name}\n'
        f'Email    : {sender_email}\n'
        f'Subjek   : {subject_line}\n'
        f'Waktu    : {timestamp_str}\n\n'
        f'Pesan:\n{contact_obj.message}\n'
    )

    safe_name = escape(sender_name)
    safe_email = escape(sender_email)
    safe_subject = escape(subject_line)
    safe_message_html = escape(contact_obj.message).replace('\n', '<br>')

    html_body = f"""
    <div style="font-family:Inter,Arial,sans-serif;max-width:600px;margin:0 auto;background:#0f172a;color:#e2e8f0;padding:24px;border-radius:12px;border:1px solid #1e293b;">
      <h2 style="margin:0 0 12px;color:#38bdf8;font-size:18px;">Pesan Baru dari Portofolio</h2>
      <p style="margin:0 0 16px;color:#94a3b8;font-size:13px;">Diterima pada {escape(timestamp_str)} (tersimpan juga di Django Admin)</p>
      <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:16px;">
        <tr><td style="padding:6px 0;color:#94a3b8;width:90px;">Nama</td><td style="padding:6px 0;color:#f8fafc;font-weight:600;">{safe_name}</td></tr>
        <tr><td style="padding:6px 0;color:#94a3b8;">Email</td><td style="padding:6px 0;"><a href="mailto:{safe_email}" style="color:#38bdf8;">{safe_email}</a></td></tr>
        <tr><td style="padding:6px 0;color:#94a3b8;">Subjek</td><td style="padding:6px 0;color:#f8fafc;">{safe_subject}</td></tr>
      </table>
      <div style="background:#020617;border:1px solid #1e293b;border-radius:8px;padding:16px;font-size:14px;line-height:1.6;color:#e2e8f0;">
        {safe_message_html}
      </div>
      <p style="margin:16px 0 0;font-size:12px;color:#64748b;">Balas email ini langsung untuk membalas ke {safe_email}.</p>
    </div>
    """.strip()

    from_email = (
        getattr(settings, 'DEFAULT_FROM_EMAIL', '')
        or getattr(settings, 'EMAIL_HOST_USER', '')
        or 'noreply@portofolio-maheza-novrayuda.vercel.app'
    )

    try:
        msg = EmailMultiAlternatives(
            subject=email_subject,
            body=text_body,
            from_email=from_email,
            to=recipients,
            reply_to=[f'{sender_name} <{sender_email}>'],
        )
        msg.attach_alternative(html_body, 'text/html')
        msg.send(fail_silently=False)

        contact_obj.email_notified = True
        contact_obj.notification_error = ''
        contact_obj.save(update_fields=['email_notified', 'notification_error'])
    except Exception as exc:
        contact_obj.email_notified = False
        contact_obj.notification_error = str(exc)[:250]
        contact_obj.save(update_fields=['email_notified', 'notification_error'])
        logger.warning('Contact email notification failed for message_id=%s: %s', contact_obj.pk, exc)

    return contact_obj
