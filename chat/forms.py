from django import forms
from .models import AIModel


class ConversationTitleForm(forms.Form):
    title = forms.CharField(
        max_length=255,
        label='عنوان گفتگو',
        widget=forms.TextInput(attrs={'placeholder': 'عنوان جدید گفتگو'})
    )


class ModelSelectForm(forms.Form):
    model = forms.ModelChoiceField(
        queryset=AIModel.objects.filter(is_active=True),
        empty_label=None,
        label='مدل'
    )
