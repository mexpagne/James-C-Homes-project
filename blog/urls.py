from django.urls import path
from . import views

urlpatterns = [
    path('', views.BlogHome.as_view(), name='blog_home'),
    path('post_detail/<int:pk>/', views.post_detail, name='post_detail'),
    path('like-post/<int:pk>/', views.like_post, name='like_post'),
    path('add_comment/<int:post_id>/', views.add_comment, name='add_comment'),
    path('add_reply/<int:comment_id>/', views.add_reply, name='add_reply'),
    path('add_to_reply/<int:reply_id>/', views.add_to_reply, name='add_to_reply'),
    path('post_search', views.post_search, name='post_search'),
]
