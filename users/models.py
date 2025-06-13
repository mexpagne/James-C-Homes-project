from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from PIL import Image
import os


# Create your models here.
class Realtor(models.Model):
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True)
    avatar = models.ImageField(upload_to='realtors/images', default='img/avatar.png', null=True, blank=True)
    facebook = models.CharField(max_length=250, blank=True)
    twitter = models.CharField(max_length=250, blank=True)
    instagram = models.CharField(max_length=250, blank=True)
    full_name = models.CharField(max_length=250, blank=True)
    verified = models.BooleanField(default=False, null=True, blank=True)
    joined = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return self.user.username
    
    def count_properties(self):
        return self.properties.count()

    def save(self, *args, **kwargs):
        for field in ['facebook', 'twitter', 'instagram']:
            url = getattr(self, field)
            if url and not url.startswith('http'):
                setattr(self, field, f'https://{url}')
        super().save(*args, **kwargs)
        
        if self.avatar and os.path.exists(self.avatar.path):

            sit = Image.open(self.avatar.path)

            if sit.height > 250 or sit.width > 250:
                output_size = (250, 250)
                sit.thumbnail(output_size)
                sit.save(self.avatar.path)

   
""" 
 def url_save(self, *args, **kwargs):
        
        super().save(*args, **kwargs)
           
def create_profile(sender, instance, created, **kwargs):
    if created:
        user_profile = Realtor(user=instance)
        user_profile.save()

post_save.connect(create_profile, sender=User)
"""