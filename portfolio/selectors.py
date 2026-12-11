from django.core.cache import cache

from .models import (
    Achievement,
    Certificate,
    Education,
    Experience,
    Profile,
    Project,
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

    overview = {
        'profile': profile,
        'skills': skills,
        'skills_by_category': skills_by_category,
        'projects': projects,
        'featured_projects': featured_projects,
        'achievements': achievements,
        'featured_achievements': featured_achievements,
        'certificates': certificates,
        'featured_certificates': featured_certificates,
        'educations': educations,
        'experiences': experiences,
        'featured_experiences': featured_experiences,
        'project_count': len(projects),
        'skill_count': len(skills),
        'achievement_count': len(achievements),
        'certificate_count': len(certificates),
        'experience_count': len(experiences),
    }
    cache.set(PORTFOLIO_OVERVIEW_CACHE_KEY, overview, PORTFOLIO_OVERVIEW_TTL_SECONDS)
    return overview
