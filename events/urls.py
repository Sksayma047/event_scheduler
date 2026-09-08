"""URL configuration for the events application."""

from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────────────────────
    path('register/', views.register_view, name='register'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),

    # ── Events CRUD ───────────────────────────────────────────────────────────
    path('',                      views.EventListView.as_view(),   name='event_list'),
    path('events/<int:pk>/',      views.EventDetailView.as_view(), name='event_detail'),
    path('events/create/',        views.EventCreateView.as_view(), name='event_create'),
    path('events/<int:pk>/edit/', views.EventUpdateView.as_view(), name='event_update'),
    path('events/<int:pk>/delete/', views.EventDeleteView.as_view(), name='event_delete'),
]
