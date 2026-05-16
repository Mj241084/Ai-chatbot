# accounts/forms.py
from django import forms
from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r'^09\d{9}$',
    message="شماره موبایل باید با 09 شروع شده و 11 رقم باشد."
)

class PhoneForm(forms.Form):
    phone = forms.CharField(
        label='شماره موبایل',
        validators=[phone_validator],
        widget=forms.TextInput(attrs={'placeholder': 'مثال: 09123456789', 'dir': 'ltr'})
    )

class VerifyCodeForm(forms.Form):
    code = forms.CharField(
        label='کد تایید',
        max_length=6,
        widget=forms.TextInput(attrs={'placeholder': 'کد ۶ رقمی', 'dir': 'ltr', 'autocomplete': 'one-time-code'})
    )

class RegisterNameForm(forms.Form):
    first_name = forms.CharField(
        label='نام شما',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'نام خود را وارد کنید'})
    )