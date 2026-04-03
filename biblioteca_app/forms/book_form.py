from django import forms

from biblioteca_app.models.author import Author
from biblioteca_app.models.book import Book


class BookForm(forms.ModelForm):

    author = forms.ModelChoiceField(
        queryset=Author.objects.all(),
        empty_label="Seleccione un autor",
        widget=forms.Select(
            attrs={
                'class':'form-select'
            }
        )
    )


    
    class Meta:
        model = Book
        fields = ["title", "author"]
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ingrese el título del libro'
                }
            ),
        }