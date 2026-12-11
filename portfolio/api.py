from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from .models import Project
from .selectors import filter_projects_queryset, get_portfolio_overview
from .utils import problem_detail_response


def _serialize_project(project: Project) -> dict:
    return {
        'id': project.pk,
        'title': project.title,
        'slug': project.slug,
        'url': project.get_absolute_url(),
        'domain_category': project.domain_category,
        'domain_category_label': project.get_domain_category_display(),
        'description': project.description,
        'preview_image_url': project.preview_image_url,
        'github_link': project.github_link or '',
        'demo_link': project.demo_link or '',
        'created_at': project.created_at.isoformat(),
        'metrics': project.metrics or '',
        'featured': project.featured,
        'skills': [s.name for s in project.skills.all()],
    }


def _serialize_publication(pub) -> dict:
    return {
        'id': pub.pk,
        'title': pub.title,
        'slug': pub.slug,
        'authors': pub.authors,
        'journal': pub.journal,
        'volume_issue': pub.volume_issue,
        'pages': pub.pages,
        'published_date': pub.published_date.isoformat(),
        'doi': pub.doi or '',
        'url': pub.url or (f'https://doi.org/{pub.doi}' if pub.doi else ''),
        'abstract': pub.abstract,
        'index_badge': pub.index_badge,
        'is_featured': pub.is_featured,
    }


@require_GET
@cache_control(no_store=True, no_cache=True, max_age=0)
def health_api(request):
    """Verify application and database connectivity."""
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
    except Exception:
        return problem_detail_response(
            request,
            status=503,
            title='Service Unavailable',
            detail='Database connection check failed.',
            problem_type='https://httpstatuses.com/503',
        )

    return JsonResponse({'status': 'ok', 'database': 'connected'})


@require_GET
@cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400)
def profile_api(request):
    """Return public profile summary and portfolio counters (no private PII)."""
    overview = get_portfolio_overview()
    profile = overview['profile']
    if not profile:
        return problem_detail_response(
            request,
            status=404,
            title='Not Found',
            detail='Public profile has not been configured.',
            problem_type='https://httpstatuses.com/404',
        )

    return JsonResponse({
        'name': profile.name,
        'hero_title': profile.hero_title,
        'bio': profile.bio,
        'location': profile.location,
        'github_url': profile.github_url,
        'linkedin_url': profile.linkedin_url,
        'avatar_url': profile.avatar_optimized_url,
        'stats': {
            'projects': overview['project_count'],
            'experiences': overview['experience_count'],
            'certificates': overview['certificate_count'],
            'skills': overview['skill_count'],
            'publications': overview['publication_count'],
        },
    })


@require_GET
@cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400)
def projects_list_api(request):
    """Return filtered and paginated projects with strict parameter validation."""
    featured_raw = request.GET.get('featured')
    featured: bool | None = None
    if featured_raw is not None:
        if featured_raw.lower() == 'true':
            featured = True
        elif featured_raw.lower() == 'false':
            featured = False
        else:
            return problem_detail_response(
                request,
                status=400,
                title='Invalid Query Parameter',
                detail='Parameter "featured" harus bernilai "true" atau "false".',
                problem_type='https://httpstatuses.com/400',
            )

    category = request.GET.get('category', '').strip() or None
    valid_categories = {choice[0] for choice in Project.DomainCategory.choices}
    if category is not None and category not in valid_categories:
        return problem_detail_response(
            request,
            status=400,
            title='Invalid Query Parameter',
            detail=f'Kategori "{category}" tidak valid. Pilihan: {", ".join(sorted(valid_categories))}.',
            problem_type='https://httpstatuses.com/400',
        )

    try:
        limit = int(request.GET.get('limit', 24))
        offset = int(request.GET.get('offset', 0))
    except ValueError:
        return problem_detail_response(
            request,
            status=400,
            title='Invalid Query Parameter',
            detail='Parameter "limit" dan "offset" harus berupa bilangan bulat.',
            problem_type='https://httpstatuses.com/400',
        )

    if limit < 1 or limit > 50 or offset < 0:
        return problem_detail_response(
            request,
            status=400,
            title='Invalid Query Parameter',
            detail='Parameter "limit" harus antara 1 dan 50 serta "offset" >= 0.',
            problem_type='https://httpstatuses.com/400',
        )

    search_query = request.GET.get('q', '').strip()[:100] or None
    qs = filter_projects_queryset(featured=featured, category=category, query=search_query)
    total = qs.count()
    items = list(qs[offset : offset + limit])

    return JsonResponse({
        'count': total,
        'limit': limit,
        'offset': offset,
        'results': [_serialize_project(p) for p in items],
    })


@require_GET
@cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400)
def project_detail_api(request, slug: str):
    """Return single project detail JSON or RFC 7807 404."""
    project = Project.objects.prefetch_related('skills').filter(slug=slug).first()
    if not project:
        return problem_detail_response(
            request,
            status=404,
            title='Project Not Found',
            detail=f'Proyek dengan slug "{slug}" tidak ditemukan.',
            problem_type='https://httpstatuses.com/404',
        )
    return JsonResponse(_serialize_project(project))


@require_GET
@cache_control(public=True, max_age=300, s_maxage=3600, stale_while_revalidate=86400)
def publications_list_api(request):
    """Return verified scientific publications JSON list."""
    overview = get_portfolio_overview()
    pubs = overview['publications']
    return JsonResponse({
        'count': len(pubs),
        'results': [_serialize_publication(pub) for pub in pubs],
    })
