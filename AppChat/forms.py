from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile
from django.db import transaction

class RegisterForm(UserCreationForm):
    nickname = forms.CharField(
        max_length=30,
        required=True
    )
    
    def clean_nickname(self):
        nickname = self.cleaned_data['nickname']

        if Profile.objects.filter(nickname__iexact=nickname).exists():
            raise forms.ValidationError(
                "Este nickname ya está en uso."
            )

        return nickname

    class Meta:
        model = User
        fields = ['username', 'nickname']

    def save(self, commit=True):
        user = super().save(commit=False)

        if commit:
            with transaction.atomic():
                user.save()

                Profile.objects.create(
                    user=user,
                    nickname=self.cleaned_data['nickname']
                )

        return user