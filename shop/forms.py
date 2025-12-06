from django import forms
from .models import Review
from .models import Product
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth.forms import SetPasswordForm
import re


class KnowledgeBaseUploadForm(forms.Form):
    file = forms.FileField(label="Upload CSV File")

class ProductForm(forms.ModelForm):
    keywords = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Enter 5 keywords separated by commas'}),
        help_text="Enter 5 keywords separated by commas"
    )

    class Meta:
        model = Product
        fields = ['title', 'description', 'quantity', 'category', 'image', 'keywords']

    def clean_keywords(self):
        data = self.cleaned_data['keywords']
        keywords_list = [kw.strip() for kw in data.split(',')]
        if len(keywords_list) != 5:
            raise ValidationError("Please enter exactly 5 keywords separated by commas.")
        return ', '.join(keywords_list)

class SignupForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=150,
        required=True,
        help_text='Required. Enter your full name.',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name'        })
    )
    email = forms.EmailField(
        required=True,
        help_text='Required. Enter your university email address with student ID (up to 6 digits only) @siswa.unimas.my.',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your university email (e.g., 81800@siswa.unimas.my)'
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password'
        }),
        help_text="Password must be at least 8 characters long and include uppercase, lowercase, a number, and a special character (@, #, $, !, %, *, ?, &)."
    )

    class Meta:
        model = User
        fields = ['full_name', 'email', 'password']

    def clean_password(self):
        password = self.cleaned_data.get('password')
        pattern = re.compile(
            r'^(?=.*[a-z])'        # at least one lowercase letter
            r'(?=.*[A-Z])'         # at least one uppercase letter
            r'(?=.*\d)'            # at least one digit
            r'(?=.*[@#$!%*?&])'    # at least one special character
            r'.{8,}$'              # at least 8 characters
        )
        if not pattern.match(password):
            raise ValidationError(
                "Password must be at least 8 characters long and include uppercase, lowercase, a number, and a special character (@, #, $, !, %, *, ?, &)."            )
        return password

    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        # Validate university email domain
        if not email.endswith('@siswa.unimas.my'):
            raise ValidationError("Please use your university email address (@siswa.unimas.my).")
        
        # Validate student ID format (should be numbers before the @ symbol)
        username = email.split('@')[0]
        if not username.isdigit():
            raise ValidationError("University email should contain your student ID (numbers only) before the @ symbol.")
        
        # Validate student ID length (only up to 6 digits)
        if len(username) > 6:
            raise ValidationError("Student ID can only be up to 6 digits.")
            
        # Check if email is already registered
        if User.objects.filter(email=email).exists():
            raise ValidationError("Email is already registered.")
            
        return email

    def save(self, commit=True):
        user = super(SignupForm, self).save(commit=False)
        full_name = self.cleaned_data.get('full_name')
        if full_name:
            name_parts = full_name.strip().split(' ', 1)
            user.first_name = name_parts[0]
            user.last_name = name_parts[1] if len(name_parts) > 1 else ''
        user.email = self.cleaned_data.get('email')
        user.username = self.cleaned_data.get('email')
        user.set_password(self.cleaned_data.get('password'))
        if commit:
            user.save()
        return user

class CustomSetPasswordForm(SetPasswordForm):
    new_password = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your new password',
            'id': 'id_new_password'
        }),
        help_text="Password must be at least 8 characters long and include uppercase, lowercase, a number, and a special character (@, #, $, !, %, *, ?, &).",
    )

    def clean_new_password(self):
        password = self.cleaned_data.get('new_password')
        pattern = re.compile(
            r'^(?=.*[a-z])'        # at least one lowercase letter
            r'(?=.*[A-Z])'         # at least one uppercase letter
            r'(?=.*\d)'            # at least one digit
            r'(?=.*[@#$!%*?&])'    # at least one special character
            r'.{8,}$'              # at least 8 characters
        )
        if not pattern.match(password):
            raise ValidationError(
                "Password must be at least 8 characters long and include uppercase, lowercase, a number, and a special character (@, #, $, !, %, *, ?, &)."
            )
        return password




class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Write your review here...'
            }),
        }
