"""Admin configuration for the events application."""

from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display    = ('name', 'date', 'time', 'user', 'created_at')
    list_filter     = ('date', 'user')
    search_fields   = ('name', 'description', 'user__username')
    ordering        = ('date', 'time')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('name', 'date', 'time', 'description', 'user')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
