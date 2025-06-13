from django.contrib import admin
from .models import BlogPost, Comment, Reply, ToReply

# Register your models here.
admin.site.register(BlogPost)
admin.site.register(Comment)
admin.site.register(Reply)
admin.site.register(ToReply)