from django.db import models
from django.contrib.auth.models import User
from PIL import Image
from meta.models import ModelMeta
from ckeditor.fields import RichTextField

# Create your models here.
class BlogPost(ModelMeta, models.Model):
    title = models.CharField(max_length=300, unique=True)   
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    author_avatar = models.ImageField(upload_to='uploads/avatars', default='images/logo3.png', blank=True)
    image = models.ImageField(upload_to='uploads/post_images', default='images/logo5.PNG', blank=True)
    article = RichTextField(blank=True, null=True)
    published = models.BooleanField(default=False)
    posted_on = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)
    views = models.PositiveIntegerField(default=0)

    _metadata = {
        'title': 'get_meta_title',
        'description': 'get_meta_description',
        'image': 'get_meta_image',
        'object_type': 'get_meta_type',
        'keywords': 'get_meta_keywords',
        'url': 'get_meta_url',
    }

    def get_meta_title(self):
        return self.title

    def get_meta_description(self):
        return self.article[:160]  # or use a custom summary field

    def get_meta_image(self):
        if self.image:
            return self.image.url
        return None

    def get_meta_type(self):
        return "article"

    def get_meta_keywords(self):
        return ['real estate', 'property', 'blog', self.title]

    def get_meta_url(self):
        from django.urls import reverse
        return reverse('post_detail', args=[str(self.id)])

    def __str__(self):
        return self.title
    
    def total_likes(self):
        return self.likes.count()
    
    def get_read_time(self):
        from html import unescape
        from django.utils.html import strip_tags

        string = self.title + unescape(strip_tags(self.article))
        total_words = len((string).split())
        return round(total_words / 200)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        pit = Image.open(self.image.path)

        if pit.height > 250 or pit.width > 250:
            output_size = (250, 250)
            pit.thumbnail(output_size)
            pit.save(self.image.path)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        tit = Image.open(self.author_avatar.path)

        if tit.height > 150 or tit.width > 150:
            output_size = (100, 100)
            tit.thumbnail(output_size)
            tit.save(self.author_avatar.path)        
    
class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commenter', null=True)
    content = RichTextField()
    post = models.ForeignKey(BlogPost, related_name='comments', on_delete=models.CASCADE)
    created_on = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['created_on']

    def __str__(self):
        return f'Comment {self.content} by {self.user}'
    
    @property
    def get_replies(self):
        return self.replies.all()    
    

class Reply(models.Model):
    comment = models.ForeignKey(Comment, related_name='replies', on_delete=models.CASCADE, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='replier', null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    reply = RichTextField(null=True, blank=True)

    def __str__(self):
        return f'Reply: {self.reply} by {self.user}'

    
    class Meta:
        verbose_name_plural = 'replies'


class ToReply(models.Model):
    reply = models.ForeignKey(Reply, related_name='replies', on_delete=models.CASCADE, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='replyto', null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    reply_content = RichTextField(null=True, blank=True)

    def __str__(self):
        return f'Reply: {self.reply_content} to {self.reply}'

    
    class Meta:
        verbose_name_plural = 'toreplies'