from django.core.cache import cache
from django.db.models import Q

from .models import (
    Achievement,
    Certificate,
    Education,
    Experience,
    Profile,
    Project,
    Publication,
    Skill,
)

PORTFOLIO_OVERVIEW_CACHE_KEY = 'portfolio:overview:v1'
PORTFOLIO_OVERVIEW_TTL_SECONDS = 300


def invalidate_portfolio_cache() -> None:
    """Invalidate cached public portfolio context after content mutations."""
    cache.delete(PORTFOLIO_OVERVIEW_CACHE_KEY)


def get_portfolio_overview() -> dict:
    """Return cached public portfolio data with single-pass evaluation."""
    cached = cache.get(PORTFOLIO_OVERVIEW_CACHE_KEY)
    if cached is not None:
        return cached

    profile = Profile.objects.first()
    skills = list(Skill.objects.all())
    skills_by_category: dict[str, list[Skill]] = {}
    for skill in skills:
        skills_by_category.setdefault(skill.category, []).append(skill)

    projects = list(Project.objects.prefetch_related('skills').all())
    featured_projects = [p for p in projects if p.featured][:6]

    achievements = list(Achievement.objects.all())
    featured_achievements = [a for a in achievements if a.is_featured][:3]

    certificates = list(Certificate.objects.all())
    featured_certificates = [c for c in certificates if c.is_featured][:3]

    educations = list(Education.objects.all())

    experiences = list(
        Experience.objects.prefetch_related('skills')
        .all()
        .order_by('ordering', '-start_date')
    )
    featured_experiences = [e for e in experiences if e.is_featured]

    publications = list(Publication.objects.all())
    featured_publications = [pub for pub in publications if pub.is_featured]

    overview = {
        'profile': profile,
        'skills': skills,
        'skills_by_category': skills_by_category,
        'projects': projects,
        'featured_projects': featured_projects,
        'domain_categories': Project.DomainCategory.choices,
        'achievements': achievements,
        'featured_achievements': featured_achievements,
        'certificates': certificates,
        'featured_certificates': featured_certificates,
        'educations': educations,
        'experiences': experiences,
        'featured_experiences': featured_experiences,
        'publications': publications,
        'featured_publications': featured_publications,
        'project_count': len(projects),
        'skill_count': len(skills),
        'achievement_count': len(achievements),
        'certificate_count': len(certificates),
        'experience_count': len(experiences),
        'publication_count': len(publications),
    }
    cache.set(PORTFOLIO_OVERVIEW_CACHE_KEY, overview, PORTFOLIO_OVERVIEW_TTL_SECONDS)
    return overview


def get_project_neighbors(project: Project) -> tuple[Project | None, Project | None]:
    """Return previous and next projects relative to created_at ordering."""
    ordered_ids = list(Project.objects.order_by('-created_at', '-id').values_list('pk', flat=True))
    try:
        idx = ordered_ids.index(project.pk)
    except ValueError:
        return None, None

    prev_project = Project.objects.filter(pk=ordered_ids[idx - 1]).first() if idx > 0 else None
    next_project = (
        Project.objects.filter(pk=ordered_ids[idx + 1]).first()
        if 0 <= idx < len(ordered_ids) - 1
        else None
    )
    return prev_project, next_project


def filter_projects_queryset(
    *,
    featured: bool | None = None,
    category: str | None = None,
    query: str | None = None,
):
    """Filter projects cleanly for API and selector consumers."""
    qs = Project.objects.prefetch_related('skills').all()
    if featured is not None:
        qs = qs.filter(featured=featured)
    if category:
        qs = qs.filter(domain_category=category)
    if query:
        qs = qs.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(metrics__icontains=query)
        )
    return qs
