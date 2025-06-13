from django import forms
from .models import Realtor
from django.contrib.auth.models import User
from listings.models import Property
from ckeditor.widgets import CKEditorWidget


class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput())
    is_realtor = forms.BooleanField(required=False, label="Sign up as a Realtor")


    class Meta:
        model = User
        fields = ['username', 'email', 'password']


class RealtorProfileForm(forms.ModelForm):
    class Meta:
        model = Realtor
        fields = ['full_name', 'avatar', 'facebook', 'twitter', 'instagram']


class PropertyForm(forms.ModelForm):
    description = forms.CharField(widget=CKEditorWidget())
    class Meta:
        model = Property
        fields = ['title', 'description', 'category', 'location', 'asking_price', 'size', 'bedrooms', 'bathrooms', 'main_photo', 'status', 'ownership', 'author', 'realtor']