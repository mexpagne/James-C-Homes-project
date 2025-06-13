from django.contrib import admin
from .models import Property, Property_type, Comment, Reply, ToReply, Testimony

# Register your models here.
admin.site.register(Property_type)
admin.site.register(Property)
admin.site.register(Comment)
admin.site.register(Reply)
admin.site.register(ToReply)
admin.site.register(Testimony)
