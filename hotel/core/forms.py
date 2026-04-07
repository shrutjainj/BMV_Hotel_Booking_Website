from django import forms
from django.contrib.auth import get_user_model
from .models import Booking

User = get_user_model()

class SignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    
    password2= forms.CharField(label="confirm Password", widget=forms.PasswordInput)
    
    class Meta:
        model = User
        fields = ('email', 'username')
        
    def clean(self):
        cleaned = super().clean()
        
        if cleaned.get('password') != cleaned.get('password2'):
            raise forms.ValidationError("Password don't ther match here")
        return cleaned
    
class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    
class BookingForms(forms.ModelForm):
    class Meta:
        model = Booking
        
        fields = ['name', 'email', 'phone', 'check_in', 'check_out', 'room']
        
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date'}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }