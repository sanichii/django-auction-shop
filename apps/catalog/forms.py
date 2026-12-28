from django import forms

from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            'category',
            'title',
            'description',
            'price',
            'image',
            'sale_type',
            'auction_start',
            'auction_end',
        )
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'عنوان کالا'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'توضیحات کامل کالا'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'قیمت به تومان'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'sale_type': forms.Select(attrs={'class': 'form-select', 'id': 'id_sale_type'}),
            'auction_start': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'auction_end': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['auction_start'].input_formats = ['%Y-%m-%dT%H:%M']
        self.fields['auction_end'].input_formats = ['%Y-%m-%dT%H:%M']