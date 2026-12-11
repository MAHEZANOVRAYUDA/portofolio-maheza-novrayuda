from django.urls import path

from .api import (
    health_api,
    profile_api,
    project_detail_api,
    projects_list_api,
    publications_list_api,
)
from .views import (
    AboutView,
    ContactView,
    HomeView,
    ProjectDetailView,
    ProjectLegacyRedirectView,
    ProjectListView,
    csrf_token_api,
)

app_name = 'portfolio'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('projects/', ProjectListView.as_view(), name='projects'),
    path('projects/<int:pk>/', ProjectLegacyRedirectView.as_view(), name='project_detail_legacy'),
    path('projects/<slug:slug>/', ProjectDetailView.as_view(), name='project_detail'),
    path('api/v1/health/', health_api, name='api_health'),
    path('api/v1/csrf/', csrf_token_api, name='api_csrf'),
    path('api/v1/profile/', profile_api, name='api_profile'),
    path('api/v1/projects/', projects_list_api, name='api_projects'),
    path('api/v1/projects/<slug:slug>/', project_detail_api, name='api_project_detail'),
    path('api/v1/publications/', publications_list_api, name='api_publications'),
]
