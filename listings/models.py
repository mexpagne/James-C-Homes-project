from django.db import models
from ckeditor.fields import RichTextField
from PIL import Image
from django.contrib.auth.models import User
from django.urls import reverse
from users.models import Realtor

# Create your models here.
def image_path(instance, filename):
    return f"listings/images/{instance.id}/{filename}"


class Property_type(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.FileField(upload_to=image_path)
    description = models.CharField(max_length=400, blank=True)

    def __str__(self):
        return self.name
    

STATUS_OPTIONS = [
    ('For_Sale', 'For_Sale'),
    ('For_Rent', 'For_Rent'), 
    ('Sold', 'Sold'),
 ]

OPTIONS = [
    ('Private_Property', 'Private_Property'),
    ('Government_Owned', 'Government_Owned'),
    ('Coporate_Owned', 'Coporate_Owned'),
    ('Community_Owned', 'Community_Owned'),
    ('Family_Owned', 'Family_Owned'),
]

class Property(models.Model):
    title = models.CharField(max_length=255, unique=True)
    category = models.ForeignKey(Property_type, on_delete=models.CASCADE, null=True, blank=True)
    location = models.CharField(max_length=355, blank=True)
    asking_price = models.CharField(max_length=50, blank=True, null=True) 
    status = models.CharField(max_length=20, choices=STATUS_OPTIONS, default='Sold')
    size = models.CharField(max_length=100, blank=True, null=True)
    bathrooms = models.IntegerField(blank=True, null=True)
    bedrooms = models.IntegerField(blank=True, null=True)
    main_photo = models.FileField(upload_to=image_path, blank=True, null=True)
    description = RichTextField(null=True, blank=True)
    is_published = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ownership = models.CharField(max_length=200, choices=OPTIONS, default='Private_Property', null=True, blank=True)
    realtor = models.ForeignKey(Realtor, on_delete=models.SET_NULL, null=True, blank=True, related_name='properties')

    def __str__(self):
        return f'{self.title} by: {self.author}'
    
    class Meta:
        verbose_name_plural = 'properties'

    #def get_absolute_url(self):
     #   return reverse("property_detail", kwargs={"pk": self.pk})
    
    @property
    def get_comments(self):
        return self.comments.all()


    @property
    def count_comments(self):
        return self.comments.count()
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        pit = Image.open(self.main_photo.path)

        if pit.height > 250 or pit.width > 250:
            output_size = (250, 250)
            pit.thumbnail(output_size)
            pit.save(self.main_photo.path)

    
class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    content = RichTextField()
    property = models.ForeignKey(Property, related_name='comments', on_delete=models.CASCADE)
    created_on = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['created_on']

    def __str__(self):
        return f'Comment {self.content} by {self.user}'
    
    def get_replies(self):
        return self.replies.all()    
    

class Reply(models.Model):
    comment = models.ForeignKey(Comment, related_name='replies', on_delete=models.CASCADE, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    reply = RichTextField(null=True, blank=True)

    def __str__(self):
        return f'Reply: {self.reply} by {self.user}'

    
    class Meta:
        verbose_name_plural = 'replies'


class ToReply(models.Model):
    reply = models.ForeignKey(Reply, related_name='replies', on_delete=models.CASCADE, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    reply_content = RichTextField(null=True, blank=True)

    def __str__(self):
        return f'Reply: {self.reply_content} to {self.reply}'

    
    class Meta:
        verbose_name_plural = 'toreplies'


class Testimony(models.Model):
    client_name = models.CharField(max_length=200, default='Anonymous Client', blank=True, null=True)
    profession = models.CharField(max_length=100, blank=True)
    photo = models.ImageField(upload_to='clients/photos', null=True, blank=True)
    testimony = RichTextField(blank=False)
    created = models.DateTimeField(auto_now_add=True)
    visible = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.client_name}'s testimony"
    
    class Meta:
        verbose_name_plural = 'testimonies'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        kit = Image.open(self.photo.path)

        if kit.height > 250 or kit.width > 250:
            output_size = (150, 150)
            kit.thumbnail(output_size)
            kit.save(self.photo.path)