from django.db import models
from django import forms
import logging
from django.contrib.auth.models import User
# Create your models here.

class Users(models.Model):
    user_id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100)

    def __str__(self):
        return self.username    

class UsersForm(forms.ModelForm):
    username = forms.CharField(max_length=100, label='Username', widget=forms.TextInput(attrs={'autocomplete': 'off'}))
    logging.info(username)
    class Meta:
        model = Users
        fields = ['username']

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_messages")
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )
    
    nickname = models.CharField(
        max_length=30,
        unique=True
    )
    
    def __str__(self):
        return self.nickname