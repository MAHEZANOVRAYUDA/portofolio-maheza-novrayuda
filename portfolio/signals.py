from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver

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
from .selectors import invalidate_portfolio_cache

_PORTFOLIO_MODELS = (
    Profile,
    Skill,
    Project,
    Publication,
    Achievement,
    Certificate,
    Education,
    Experience,
)


@receiver(post_save)
@receiver(post_delete)
def clear_portfolio_cache_on_change(sender, **kwargs):
    """Clear portfolio cache whenever a tracked portfolio model changes."""
    if sender in _PORTFOLIO_MODELS:
        invalidate_portfolio_cache()


@receiver(m2m_changed, sender=Project.skills.through)
@receiver(m2m_changed, sender=Experience.skills.through)
def clear_portfolio_cache_on_m2m_change(sender, action, **kwargs):
    """Clear portfolio cache when project or experience skill tags change."""
    if action in ('post_add', 'post_remove', 'post_clear'):
        invalidate_portfolio_cache()
