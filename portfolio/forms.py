import re
from django import forms

from .models import ContactMessage

_CONTROL_CHARS_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')


class ContactForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                'class': 'hidden',
                'tabindex': '-1',
                'autocomplete': 'off',
                'aria-hidden': 'true',
            }
        ),
        label='Leave empty',
    )

    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'subject', 'message', 'website')
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'w-full px-4 py-2.5 rounded-lg bg-slate-900/60 border border-slate-700 text-slate-100 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-sky-500',
                    'placeholder': 'Nama lengkap',
                    'maxlength': '120',
                    'autocomplete': 'name',
                    'aria-required': 'true',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'class': 'w-full px-4 py-2.5 rounded-lg bg-slate-900/60 border border-slate-700 text-slate-100 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-sky-500',
                    'placeholder': 'Alamat email',
                    'autocomplete': 'email',
                    'aria-required': 'true',
                }
            ),
            'subject': forms.TextInput(
                attrs={
                    'class': 'w-full px-4 py-2.5 rounded-lg bg-slate-900/60 border border-slate-700 text-slate-100 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-sky-500',
                    'placeholder': 'Subjek (opsional)',
                    'maxlength': '150',
                }
            ),
            'message': forms.Textarea(
                attrs={
                    'class': 'w-full px-4 py-2.5 rounded-lg bg-slate-900/60 border border-slate-700 text-slate-100 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-sky-500',
                    'rows': 5,
                    'placeholder': 'Ceritakan singkat kebutuhan, project, atau pertanyaan Anda...',
                    'maxlength': '3000',
                    'aria-required': 'true',
                }
            ),
        }

    def clean_name(self):
        name = _CONTROL_CHARS_RE.sub('', self.cleaned_data.get('name', '')).strip()
        if len(name) < 2:
            raise forms.ValidationError('Nama lengkap minimal 2 karakter.')
        if len(name) > 120:
            raise forms.ValidationError('Nama lengkap maksimal 120 karakter.')
        return name

    def clean_subject(self):
        subject = _CONTROL_CHARS_RE.sub('', self.cleaned_data.get('subject', '')).strip()
        if len(subject) > 150:
            raise forms.ValidationError('Subjek maksimal 150 karakter.')
        return subject

    def clean_message(self):
        message = _CONTROL_CHARS_RE.sub('', self.cleaned_data.get('message', '')).strip()
        if len(message) < 10:
            raise forms.ValidationError('Pesan minimal 10 karakter agar konteksnya jelas.')
        if len(message) > 3000:
            raise forms.ValidationError('Pesan maksimal 3000 karakter.')
        return message

    def clean_website(self):
        website = self.cleaned_data.get('website')
        if website:
            raise forms.ValidationError('Spam terdeteksi!')
        return website
