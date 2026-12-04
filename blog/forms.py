# blog\forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import FileExtensionValidator
from .models import User, Contact, Comment


class ProfileForm(forms.ModelForm):

    image = forms.ImageField(
        label='Foto de perfil',
        required=False,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp'])],
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.webp'})
    )

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 2 * 1024 * 1024:
            raise forms.ValidationError('A imagem não pode ultrapassar 2 MB.')
        return image

    class Meta:
        model = User
        fields = ['name', 'email', 'birth_date', 'image', 'metadata',]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            'metadata': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class RegisterForm(UserCreationForm):

    image = forms.ImageField(
        label='Foto de perfil',
        required=False,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp'])],
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.webp'})
    )

    email = forms.EmailField(
        label='E-mail',
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 2 * 1024 * 1024:
            raise forms.ValidationError('A imagem não pode ultrapassar 2 MB.')
        return image

    class Meta:
        model = User
        fields = ['name', 'username', 'email', 'birth_date', 'image', 'metadata',]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            'metadata': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['password1'].label = 'Senha'
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].label = 'Confirme a senha'
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
        self.order_fields(['name', 'username', 'email', 'birth_date', 'image', 'metadata', 'password1', 'password2',])


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'minlength': 2}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'minlength': 3}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'minlength': 4}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Escreva seu comentário...',
            }),
        }
        labels = {'text': 'Seu comentário'}
