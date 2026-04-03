from django import forms
from biblioteca_app.models.publisher import Publisher


class PublisherForm(forms.ModelForm):
    
    class Meta:
        model = Publisher
        fields = ("name","books")
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class':'form-control',
                    'placeholder':'Ingrese nombre de la publicación'
                }
            ),
            'books': forms.SelectMultiple(attrs={
                'class': 'form-select',
            }),
        }
