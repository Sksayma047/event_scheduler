"""Views for the events application — auth + full Event CRUD."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, DetailView,
    CreateView, UpdateView, DeleteView,
)

from .forms import UserRegistrationForm, UserLoginForm, EventForm
from .models import Event


# ── Authentication Views ───────────────────────────────────────────────────────

def register_view(request):
    """Create a new user account and log them in immediately."""
    if request.user.is_authenticated:
        return redirect('events:event_list')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return redirect('events:event_list')
        messages.error(request, "Please fix the errors below.")
    else:
        form = UserRegistrationForm()

    return render(request, 'events/register.html', {'form': form})


def login_view(request):
    """Authenticate and log in an existing user."""
    if request.user.is_authenticated:
        return redirect('events:event_list')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next') or 'events:event_list'
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(next_url)
        messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm(request)

    return render(request, 'events/login.html', {'form': form})


def logout_view(request):
    """Log out the current user (POST only to protect against CSRF)."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, "You have been logged out successfully.")
    return redirect('events:login')


# ── Event CRUD Views ───────────────────────────────────────────────────────────

class EventListView(LoginRequiredMixin, ListView):
    """List all events belonging to the logged-in user."""
    model               = Event
    template_name       = 'events/event_list.html'
    context_object_name = 'events'
    paginate_by         = 10

    def get_queryset(self):
        return Event.objects.filter(user=self.request.user).order_by('date', 'time')


class EventDetailView(LoginRequiredMixin, DetailView):
    """Show full details for a single event (owner only)."""
    model               = Event
    template_name       = 'events/event_detail.html'
    context_object_name = 'event'

    def get_queryset(self):
        # Ensures users cannot view other users' events by manipulating the URL
        return Event.objects.filter(user=self.request.user)


class EventCreateView(LoginRequiredMixin, CreateView):
    """Create a new event for the logged-in user."""
    model         = Event
    form_class    = EventForm
    template_name = 'events/event_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user   # pass user for conflict validation
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, f"Event '{form.instance.name}' created successfully!")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please fix the errors below.")
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = 'Create New Event'
        ctx['submit_label'] = 'Create Event'
        return ctx


class EventUpdateView(LoginRequiredMixin, UpdateView):
    """Update an existing event (owner only)."""
    model         = Event
    form_class    = EventForm
    template_name = 'events/event_form.html'

    def get_queryset(self):
        return Event.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, f"Event '{form.instance.name}' updated successfully!")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please fix the errors below.")
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = f"Edit: {self.object.name}"
        ctx['submit_label'] = 'Save Changes'
        return ctx


class EventDeleteView(LoginRequiredMixin, DeleteView):
    """Delete an event after confirmation (owner only)."""
    model         = Event
    template_name = 'events/event_confirm_delete.html'
    success_url   = reverse_lazy('events:event_list')

    def get_queryset(self):
        return Event.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Event deleted successfully.")
        return super().form_valid(form)
