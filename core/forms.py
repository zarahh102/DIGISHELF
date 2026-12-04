
from django import forms
from .models import Book


class BookForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            'title',
            'author',
            'category',
            'description',
            'published_year',
            'cover_image',
            'pdf_file',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter book title'
            }),

            'author': forms.TextInput(attrs={
                'placeholder': 'Enter author name'
            }),

            'category': forms.TextInput(attrs={
                'placeholder': 'Enter book category'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Enter book description',
                'rows': 5
            }),

            'published_year': forms.NumberInput(attrs={
                'placeholder': 'Enter publication year'
            }),

            'cover_image': forms.URLInput(attrs={
                'placeholder': 'Enter book cover image URL'
            }),
        }
