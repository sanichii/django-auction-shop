from django import forms

from .models import Bid


class BidForm(forms.ModelForm):
    class Meta:
        model = Bid
        fields = ('amount',)
        labels = {
            'amount': 'مبلغ پیشنهادی شما (تومان)',
        }
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'مبلغ بالاتر از پیشنهاد فعلی...',
            }),
        }