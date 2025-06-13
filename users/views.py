from django.shortcuts import render, redirect, get_object_or_404
from .forms import UserRegisterForm, RealtorProfileForm, PropertyForm
from django.contrib import messages
from .models import Realtor
from django.contrib.auth.decorators import login_required
from listings.models import Property
from django.contrib.auth import views as auth_views
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.contrib.auth import login, logout


# Create your views here.
def register(request):
    if request.method == 'POST':
        user_form = UserRegisterForm(request.POST)
        realtor_form = RealtorProfileForm(request.POST, request.FILES)


        if user_form.is_valid() and (not user_form.cleaned_data['is_realtor'] or realtor_form.is_valid()):
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()

            if user_form.cleaned_data['is_realtor']:
                realtor = realtor_form.save(commit=False)
                realtor.user = user
                realtor.save()
                login(request, user)

            messages.success(request, 'Account created Successfully')
            return redirect('home')
    else:
        user_form = UserRegisterForm()
        realtor_form = RealtorProfileForm()

    return render(request, 'users/register.html', {
        'user_form':  user_form,
        'realtor_form': realtor_form
    })


class UserLoginView(SuccessMessageMixin, auth_views.LoginView):
    success_url = reverse_lazy('listings:home')
    template_name = 'users/login.html'
    success_message = 'You have been signed in successfully✅'


def logout_user(request):
    logout(request)
    return redirect('login')

def realtor_properties(request, realtor_id):
    realtor = get_object_or_404(Realtor, id=realtor_id)
    properties = Property.objects.filter(realtor=realtor, is_published=True).order_by('-created')
    return render(request, 'users/realtor_properties.html', {
        'realtor': realtor,
        'properties': properties
    })
        
@login_required
def create_property(request):
    if not hasattr(request.user, 'realtor'):
        return redirect('register')
    
    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES)
        if form.is_valid():
            property = form.save(commit=False)
            property.realtor = request.user.realtor
            property.save()
            return redirect('property_detail', pk=property.pk)
    else:
        form = PropertyForm()

    return render(request, 'users/create_property.html', {'form': form})