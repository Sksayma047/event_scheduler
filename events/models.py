"""Models for the events application."""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Event(models.Model):
    """A scheduled event owned by a user."""

    name = models.CharField(max_length=200)
    date = models.DateField()
    time = models.TimeField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='events',
    )

    class Meta:
        ordering = ['date', 'time']
        # Prevent the same user from booking the same slot twice
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'date', 'time'],
                name='unique_event_per_user_datetime',
            )
        ]
        verbose_name = 'Event'
        verbose_name_plural = 'Events'

    def __str__(self):
        return f"{self.name} — {self.date} at {self.time:%H:%M}"

    def get_absolute_url(self):
        return reverse('events:event_detail', kwargs={'pk': self.pk})
