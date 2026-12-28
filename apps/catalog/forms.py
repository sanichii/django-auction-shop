from django import forms

from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            'category',
            'title',
            'brand',
            'model_name',
            'year',
            'mileage',
            'transmission',
            'color',
            'engine',
            'condition',
            'description',
            'price',
            'image',
            'sale_type',
            'auction_start',
            'auction_end',
        )
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً Porsche 911 Carrera S'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً Porsche'}),
            'model_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً 911 Carrera S'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً 2022'}),
            'mileage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'کارکرد به کیلومتر'}),
            'transmission': forms.Select(attrs={'class': 'form-select'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً قرمز / مشکی متالیک'}),
            'engine': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً 3.0L Twin-Turbo'}),
            'condition': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'قیمت به تومان'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'sale_type': forms.Select(attrs={'class': 'form-select'}),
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