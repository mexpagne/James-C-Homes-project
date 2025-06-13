from django.urls import path
from . import views
from django.contrib import messages
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_out


urlpatterns = [
    path('register', views.register, name='register'),
    path('add_property', views.create_property, name='create_property'),
    path('login/',views.UserLoginView.as_view(), name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('realtor_properties/<int:realtor_id>/properties', views.realtor_properties, name='realtor_properties'),
]

@receiver(user_logged_out)
def on_user_logged_out(sender, request, user, **kwargs):
    msg = "Did you sign out in error? Let us get you back ASAP"
    messages.add_message(request, messages.INFO, msg)