from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    username = forms.CharField(
        label="Usuario",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Usuario"
            }
        )
    )

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Contraseña"
            }
        )
    )

    password2 = forms.CharField(
        label="Repetir contraseña",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Repita contraseña"
            }
        )
    )

    class Meta:
        model = User
        fields = ("username", "password1", "password2")

    
    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username = username).exists():
            raise forms.ValidationError("Este usuario ya existe, por favor elige otro")
        return username
