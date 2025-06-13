from django import forms
from .models import Comment, Reply, ToReply, Testimony, Property 
from ckeditor.widgets import CKEditorWidget

# Create your views here.
class TestimonyForm(forms.ModelForm):
    testimony = forms.CharField(widget=CKEditorWidget())
    class Meta:
        model = Testimony
        fields = ['client_name', 'profession', 'photo', 'testimony']

    def __init__(self, *args, **kwargs):
        super(TestimonyForm, self).__init__(*args, **kwargs)

        self.fields['client_name'].widget.attrs.update({'placeholder':'Enter Your Name Please'})
        self.fields['profession'].widget.attrs.update({'placeholder':'Tell us what you do'})
        self.fields['testimony'].widget.attrs.update({'placeholder':'Kindly Share your Testimony'})


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content','active']

    def __init__(self, *args, **kwargs):
        super(CommentForm, self).__init__(*args, **kwargs)

        self.fields['content'].widget.attrs.update({'placeholder':'Leave a comment on the post'})


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ['reply']

    def __init__(self, *args, **kwargs):
        super(ReplyForm, self).__init__(*args, **kwargs)

        self.fields['reply'].widget.attrs.update({'placeholder':'Leave a reply to this comment'})


class ToReplyForm(forms.ModelForm):
    class Meta:
        model = ToReply
        fields = ['reply_content']

    def __init__(self, *args, **kwargs):
        super(ToReplyForm, self).__init__(*args, **kwargs)

        self.fields['reply_content'].widget.attrs.update({'placeholder': 'Add to this comment thread🧵'})


class AddPropertyForm(forms.ModelForm):
    description = forms.CharField(widget=CKEditorWidget())
    class Meta:
        model = Property
        fields = ['title', 'description', 'category', 'location', 'asking_price', 'size', 'bedrooms', 'bathrooms', 'main_photo', 'status', 'ownership']

    def __init__(self, *args, **kwargs):
        super(AddPropertyForm, self).__init__(*args, **kwargs)

        self.fields['description'].widget.attrs.update({'placeholder': 'Kindly add your contact details so that our realtors can reach out'})