from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True, label='이메일')

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        labels = {
            'username': '아이디',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            field.help_text = ''


class ChargeForm(forms.Form):
    AMOUNT_CHOICES = [
        (5000, '5,000원'),
        (10000, '10,000원'),
        (30000, '30,000원'),
        (50000, '50,000원'),
        (100000, '100,000원'),
    ]
    amount = forms.ChoiceField(
        choices=AMOUNT_CHOICES,
        label='충전 금액',
        widget=forms.RadioSelect,
    )