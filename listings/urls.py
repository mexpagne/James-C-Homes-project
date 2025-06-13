from django.urls import path
from . import views


urlpatterns = [
    path('', views.HomeListView.as_view(), name='home'),
    path('properties/type/<str:type_name>/', views.PropertyByTypeListView.as_view(), name='property_by_type'),
    path('property_detail/<int:pk>/', views.PropertyDetailView.as_view(), name='property_detail'),
    path('add_comment/<int:property_id>/', views.add_comment, name='add_comment'),
    path('add_reply/<int:comment_id>/', views.add_reply, name='add_reply'),
    path('add_to_reply/<int:reply_id>/', views.add_to_reply, name='add_to_reply'),
    path('contact/', views.contact_view, name='contact'),
    path('about', views.AboutUsView.as_view(), name='about'),
    path('add_testimony', views.add_testimony, name='add_testimony'),
    path('search/', views.search, name='search'),
    path('adertise/', views.create_advert, name='advert'),
]
