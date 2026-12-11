from django.urls import path

from .views import (
    AboutView,
    ContactView,
    HomeView,
    ProjectDetailView,
    ProjectListView,
    csrf_token_api,
)

app_name = 'portfolio'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('projects/', ProjectListView.as_view(), name='projects'),
    path('projects/<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('api/v1/csrf/', csrf_token_api, name='api_csrf'),
]
