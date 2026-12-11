from unittest.mock import patch
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from portfolio.models import ContactMessage, Profile


class ContactEmailDeliveryTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(
            name='Maheza Novrayuda',
            hero_title='AI & Data Engineer',
            bio='Bio',
            email='mahezanovrayuda@gmail.com',
        )

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        CONTACT_NOTIFY_EMAIL='',
        DEFAULT_FROM_EMAIL='noreply@portofolio-maheza-novrayuda.vercel.app',
    )
    def test_contact_submission_saves_to_admin_and_emails_profile_email(self):
        resp = self.client.post(
            reverse('portfolio:contact'),
            {
                'name': 'Raka Pratama',
                'email': 'raka@company.co.id',
                'subject': 'Penawaran Proyek AI',
                'message': 'Halo Maheza, kami tertarik berdiskusi mengenai sistem RAG.',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg_obj = ContactMessage.objects.first()
        self.assertTrue(msg_obj.email_notified)
        self.assertEqual(msg_obj.notification_error, '')

        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(sent.to, ['mahezanovrayuda@gmail.com'])
        self.assertEqual(sent.reply_to, ['Raka Pratama <raka@company.co.id>'])
        self.assertIn('Raka Pratama', sent.subject)
        self.assertIn('Penawaran Proyek AI', sent.subject)
        self.assertIn('sistem RAG', sent.body)

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        CONTACT_NOTIFY_EMAIL='mahezanovrayuda@gmail.com, backup@example.com',
    )
    def test_contact_email_escapes_html_and_supports_multiple_recipients(self):
        resp = self.client.post(
            reverse('portfolio:contact'),
            {
                'name': '<b>Attacker</b>',
                'email': 'xss@example.com',
                'subject': 'Test <script>alert(1)</script>',
                'message': 'Pesan uji keamanan HTML <img src=x onerror=alert(1)> yang valid.',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(set(sent.to), {'mahezanovrayuda@gmail.com', 'backup@example.com'})
        # Verify HTML alternative escapes unsafe tags
        html_alt = next((content for content, mimetype in sent.alternatives if mimetype == 'text/html'), '')
        self.assertTrue(html_alt)
        self.assertNotIn('<script>', html_alt)
        self.assertIn('&lt;script&gt;', html_alt)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_smtp_failure_still_persists_contact_message_for_admin(self):
        with patch('django.core.mail.EmailMultiAlternatives.send', side_effect=OSError('SMTP connection refused')):
            resp = self.client.post(
                reverse('portfolio:contact'),
                {
                    'name': 'Sinta Dewi',
                    'email': 'sinta@example.com',
                    'subject': 'Konsultasi Data',
                    'message': 'Pesan ini harus tetap tersimpan di Django Admin walau SMTP gagal.',
                },
                HTTP_X_REQUESTED_WITH='XMLHttpRequest',
            )

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg_obj = ContactMessage.objects.first()
        self.assertFalse(msg_obj.email_notified)
        self.assertIn('SMTP connection refused', msg_obj.notification_error)
