import logging

from django.contrib import messages
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control, never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET
from django.views.generic import DetailView, FormView, TemplateView
from django_ratelimit.decorators import ratelimit

from .forms import ContactForm
from .models import Profile, Project
from .selectors import get_portfolio_overview
from .utils import get_client_ip, problem_detail_response

logger = logging.getLogger(__name__)


@require_GET
@ensure_csrf_cookie
@cache_control(no_store=True, no_cache=True, must_revalidate=True, max_age=0)
def csrf_token_api(request):
    """Issue a fresh CSRF cookie/token on demand without polluting edge-cached HTML."""
    return JsonResponse({'csrfToken': get_token(request)})


@method_decorator(
    cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400),
    name='dispatch',
)
class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_portfolio_overview())
        context['form'] = ContactForm()
        context['active_page'] = 'home'
        context['target_section'] = 'home'
        return context


@method_decorator(
    cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400),
    name='dispatch',
)
class AboutView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_portfolio_overview())
        context['form'] = ContactForm()
        context['active_page'] = 'about'
        context['target_section'] = 'about'
        return context


@method_decorator(
    cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400),
    name='dispatch',
)
class ProjectListView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_portfolio_overview())
        context['form'] = ContactForm()
        context['active_page'] = 'projects'
        context['target_section'] = 'projects'
        return context


@method_decorator(never_cache, name='dispatch')
@method_decorator(ratelimit(key=get_client_ip, rate='5/h', block=False), name='post')
class ContactView(FormView):
    template_name = 'home.html'
    form_class = ContactForm
    success_url = reverse_lazy('portfolio:contact')

    def _is_ajax(self) -> bool:
        return (
            self.request.headers.get('x-requested-with') == 'XMLHttpRequest'
            or 'application/json' in self.request.headers.get('accept', '')
        )

    def post(self, request, *args, **kwargs):
        if getattr(request, 'limited', False):
            detail = 'Terlalu banyak pengiriman pesan dari IP Anda. Silakan tunggu sebelum mencoba kembali.'
            if self._is_ajax():
                return problem_detail_response(
                    request,
                    status=429,
                    title='Too Many Requests',
                    detail=detail,
                    problem_type='https://httpstatuses.com/429',
                )
            messages.error(request, detail)
            form = self.get_form()
            return self.render_to_response(self.get_context_data(form=form), status=429)
        return super().post(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        common = get_portfolio_overview()
        for key, val in common.items():
            if key not in context:
                context[key] = val
        context['active_page'] = 'contact'
        context['target_section'] = 'contact'
        return context

    def form_valid(self, form):
        from django.conf import settings
        from django.core.mail import send_mail

        obj = form.save()

        try:
            send_mail(
                subject=f'Pesan baru dari {obj.name}',
                message=obj.message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'webmaster@localhost'),
                recipient_list=[getattr(settings, 'CONTACT_NOTIFY_EMAIL', 'admin@localhost')],
                fail_silently=False,
            )
        except Exception as exc:
            logger.warning('Contact email notification failed for message_id=%s: %s', obj.pk, exc)

        if self._is_ajax():
            return JsonResponse({
                'success': True,
                'message': 'Terima kasih! Pesan Anda sudah berhasil terkirim. Saya akan segera merespons secepatnya.',
            })

        messages.success(self.request, 'Terima kasih! Pesan Anda sudah berhasil terkirim.')
        return super().form_valid(form)

    def form_invalid(self, form):
        if self._is_ajax():
            return JsonResponse(
                {
                    'success': False,
                    'message': 'Mohon periksa kembali kolom formulir yang belum sesuai.',
                    'errors': {k: [str(err) for err in v] for k, v in form.errors.items()},
                },
                status=400,
            )

        return super().form_invalid(form)


@method_decorator(
    cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400),
    name='dispatch',
)
class ProjectDetailView(DetailView):
    model = Project
    template_name = 'project_detail.html'
    context_object_name = 'project'

    def get_queryset(self):
        return Project.objects.prefetch_related('skills')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = Profile.objects.first()
        project = self.object

        ordered_pks = list(Project.objects.order_by('-created_at').values_list('pk', flat=True))
        try:
            idx = ordered_pks.index(project.pk)
        except ValueError:
            idx = -1

        prev_project = Project.objects.filter(pk=ordered_pks[idx - 1]).first() if idx > 0 else None
        next_project = (
            Project.objects.filter(pk=ordered_pks[idx + 1]).first()
            if 0 <= idx < len(ordered_pks) - 1
            else None
        )
        context['profile'] = profile
        context['active_page'] = 'projects'
        context['prev_project'] = prev_project
        context['next_project'] = next_project
        return context
