from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count, Q
from django.views.generic import ListView, TemplateView, DetailView
from .models import Property_type, Property, Comment, Reply, Testimony
from .forms import CommentForm, ReplyForm, ToReplyForm, TestimonyForm, AddPropertyForm
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import  settings
from users.models import Realtor
from django.core.paginator import Paginator 


# Create your views here.
def search(request):
    # check if user filled out the search form:
    if request.method == 'POST':
        # capture the form data
        searched = request.POST['searched']
        # look up the data in the database
        searched = Property.objects.filter(Q(title__icontains=searched) | Q(location__icontains=searched) | Q(description__icontains=searched))
        # Test for Null inputs
        if not searched:
            message = "Sorry, We couldn't find any Property that matches your search; but you can try describing it more 😊"
            messages.add_message(request, messages.SUCCESS, message)
            return render(request, 'listings/search.html', {})
        else:
            # Return search results
            return render(request, 'listings/search.html', {'searched':searched})
    else:
        return render(request, 'listings/search.html')

class HomeListView(TemplateView):
    template_name = 'listings/home.html'
   
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        request = self.request
        page_featured = request.GET.get('featured_page')
        page_sale = request.GET.get('sale_page')
        page_rent = request.GET.get('rent_page')

        # Base querysets
        featured_qs = Property.objects.filter(is_published=True).order_by('-created')
        for_sale_qs = Property.objects.filter(status='For_Sale').order_by('-created')
        for_rent_qs = Property.objects.filter(status='For_Rent').order_by('-created')

        # Paginate each one separately
        featured_paginator = Paginator(featured_qs, 6)
        sale_paginator = Paginator(for_sale_qs, 3)
        rent_paginator = Paginator(for_rent_qs, 3)

        # Get the correct page
        context['featured'] = featured_paginator.get_page(page_featured)
        context['for_sale'] = sale_paginator.get_page(page_sale)
        context['for_rent'] = rent_paginator.get_page(page_rent)

        # Other context
        context['property_types'] = Property_type.objects.annotate(property_count=Count('property'))
        context['realtors'] = Realtor.objects.filter(verified=True).annotate(property_count=Count('properties')).order_by('-joined')
        context['testimonies'] = Testimony.objects.filter(visible=True).order_by('-created')

        return context

"""
class HomeListView(TemplateView):
    template_name = 'listings/home.html'
    paginate_by = 3

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['property_types'] = Property_type.objects.annotate(property_count=Count('property'))
        context['featured'] = Property.objects.filter(is_published=True).order_by('-created') 
        context['for_sale'] = Property.objects.filter(status='For_Sale').order_by('-created')
        context['for_rent'] = Property.objects.filter(status='For_Rent').order_by('-created')
        return context
"""
    

class PropertyByTypeListView(ListView):
    template_name = 'listings/property_list_by_type.html'
    context_object_name = 'properties'

    def get_queryset(self):
        self.property_type = get_object_or_404(Property_type, name__iexact=self.kwargs['type_name'])
        return Property.objects.filter(category=self.property_type, is_published=True).order_by('-created')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['property_type'] = self.property_type
        return context
    

class PropertyDetailView(DetailView):
    model = Property
    template_name = 'listings/property-detail.html'


def add_comment(request, property_id):
    property = get_object_or_404(Property, id=property_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            if request.user.is_authenticated:
                comment.user = request.user
            comment.property = property
            comment.save()
            msg = "Your Comment was added successfully"
            messages.add_message(request, messages.SUCCESS, msg)
            return redirect('property_detail', pk=property.id)
    else:
        form = CommentForm()
        return render(request, 'listings/property-detail.html', {'form':form})

def add_reply(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            if request.user.is_authenticated:
                reply.user = request.user
            reply.comment = comment
            reply.save()
            message = "You replied to a comment now"
            messages.add_message(request, messages.SUCCESS, message)
            return redirect('property_detail', pk=comment.property.id)
    else:
        reply_form = ReplyForm()
        return render(request, 'listings/property-detail.html', {'reply_form':reply_form})


def add_to_reply(request, reply_id):
    reply = get_object_or_404(Reply, id=reply_id)
    if request.method == 'POST':
        form = ToReplyForm(request.POST)
        if form.is_valid():
            to_reply = form.save(commit=False)
            if request.user.is_authenticated:
                to_reply.user = request.user
            to_reply.reply = reply
            to_reply.save()
            message = 'Your contribution was added'
            messages.add_message(request, messages.SUCCESS, message)
            return redirect('property_detail', pk=reply.comment.property.id)
    else:
        to_form = ToReplyForm()
        return render(request, 'listings/property-detail.html', {'to_form':to_form})

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email') 
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        full_message = f"Message from {name} <{email}>:\n\n{message}"

        send_mail(
            subject,
            full_message,
            settings.DEFAULT_FROM_EMAIL,
            [settings.CONTACT_EMAIL],
            fail_silently=False,
        )

        messages.success(request, "Your Message has been sent successfully.")
        return redirect('contact')
    return render(request, 'listings/contact.html')


class AboutUsView(TemplateView):
    template_name = 'listings/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['realtors'] = Realtor.objects.annotate(property_count=Count('properties')).filter(verified=True).order_by('-joined')[:10]
        return context

def add_testimony(request):
    if request.method == 'POST':
        testimony_form = TestimonyForm(request.POST, request.FILES)
        if testimony_form.is_valid():
            testimony_form.save()
            message = 'Thanks for Sharing your Testimony about JC-Homes'
            messages.add_message(request, messages.SUCCESS, message)
            return redirect('home')
    else:
        testimony_form = TestimonyForm()
    return render(request, 'listings/testimony.html', {'testimony_form': testimony_form})


def create_advert(request):
    if request.method == 'POST':
        form = AddPropertyForm(request.POST, request.FILES)
        if form.is_valid():
            property = form.save(commit=False)            
            property.save()
            mssg = 'Your Property has been submitted for Review and will be published soon'
            messages.add_message(request, messages.SUCCESS, mssg)
            return redirect('home')
    else:
        form = AddPropertyForm()

    return render(request, 'listings/advert.html', {'form': form})