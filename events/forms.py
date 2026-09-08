"""Forms for the events application."""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

from .models import Event


# ── Authentication Forms ───────────────────────────────────────────────────────

class UserRegistrationForm(UserCreationForm):
    """Registration form extended with an email field."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """Standard login form (AuthenticationForm already handles validation)."""
    pass


# ── Event Forms ───────────────────────────────────────────────────────────────

class EventForm(forms.ModelForm):
    """
    Shared form for both creating and updating events.
    Validates that the same user cannot have two events at the same date+time.
    """

    class Meta:
        model  = Event
        fields = ['name', 'date', 'time', 'description']
        widgets = {
            # HTML5 date / time pickers
            'date':        forms.DateInput(attrs={'type': 'date'}),
            'time':        forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, user=None, **kwargs):
        """
        Accept the current user so conflict validation is scoped to them.
        On update, pass the instance kwarg as usual; the existing record is
        excluded from the conflict check.
        """
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        time = cleaned_data.get('time')

        if date and time and self.user:
            conflict_qs = Event.objects.filter(
                user=self.user,
                date=date,
                time=time,
            )
            # On update, exclude the current instance from the check
            if self.instance and self.instance.pk:
                conflict_qs = conflict_qs.exclude(pk=self.instance.pk)

            if conflict_qs.exists():
                raise forms.ValidationError(
                    "You already have an event scheduled on this date and time. "
                    "Please choose a different time slot."
                )

        return cleaned_data
