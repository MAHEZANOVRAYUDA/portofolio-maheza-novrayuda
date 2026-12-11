from django.conf import settings
from decouple import config


class SecurityHeadersMiddleware:
    """Attach strict Content-Security-Policy and Permissions-Policy headers."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.admin_prefix = '/' + config('ADMIN_URL', default='admin/').lstrip('/')

    def __call__(self, request):
        response = self.get_response(request)

        response.setdefault(
            'Permissions-Policy',
            'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
        )

        if not response.get('Content-Security-Policy'):
            is_admin = request.path.startswith(self.admin_prefix)
            script_src = "script-src 'self' 'unsafe-inline'" if (is_admin or settings.DEBUG) else "script-src 'self'"
            csp_directives = [
                "default-src 'self'",
                script_src,
                "style-src 'self' https://fonts.googleapis.com 'unsafe-inline'",
                "font-src 'self' https://fonts.gstatic.com data:",
                "img-src 'self' https://res.cloudinary.com https://opengraph.githubassets.com https://github.com https://avatars.githubusercontent.com data:",
                "connect-src 'self'",
                "object-src 'none'",
                "base-uri 'self'",
                "form-action 'self'",
                "frame-ancestors 'none'",
            ]
            response['Content-Security-Policy'] = '; '.join(csp_directives)

        return response
