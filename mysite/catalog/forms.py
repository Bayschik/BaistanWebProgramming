from decimal import Decimal, ROUND_HALF_UP

from django import forms
from django.core.exceptions import ValidationError

from .models import Product
from .validators import validate_no_repeated_chars, validate_not_only_digits
from .widgets import SuffixInput


class ProductForm(forms.ModelForm):
    discount_percent = forms.IntegerField(
        label="Скидка (%)",
        required=False,
        min_value=1,
        max_value=90,
        widget=SuffixInput(suffix="%", input_type="number", attrs={"min": 1, "max": 90}),
    )

    class Meta:
        model = Product
        fields = ["name", "description", "price", "old_price", "category", "brand", "tags", "in_stock"]
        localized_fields = ["price", "old_price"]
        help_texts = {
            "old_price": "Заполните, если на товар действует скидка.",
        }
        error_messages = {
            "name": {"required": "Введите название товара."},
        }
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Например: Смартфон Nova", "autofocus": True}
            ),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Краткое описание"}
            ),
            "price": SuffixInput(
                suffix="сом", input_type="text", attrs={"inputmode": "decimal"}
            ),
            "category": forms.RadioSelect,
            "tags": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].validators.extend([
            validate_not_only_digits,
            validate_no_repeated_chars,
        ])
        if "brand" in self.fields:
            self.fields["brand"].empty_label = "Без бренда"
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "input")

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 3:
            raise ValidationError("Название должно быть не короче 3 символов.")
        return name

    def clean(self):
        cleaned = super().clean()
        price = cleaned.get("price")
        old_price = cleaned.get("old_price")
        discount_percent = cleaned.get("discount_percent")

        if price is not None and old_price is not None and old_price <= price:
            self.add_error("old_price", "Старая цена должна быть больше цены.")

        if discount_percent is not None and old_price is not None:
            self.add_error(
                "discount_percent",
                "Укажите либо старую цену, либо скидку в процентах.",
            )

        return cleaned

    def save(self, commit=True):
        product = super().save(commit=False)
        discount_percent = self.cleaned_data.get("discount_percent")

        if discount_percent is not None and product.price is not None:
            product.old_price = product.price
            factor = (Decimal(100) - Decimal(discount_percent)) / Decimal(100)
            product.price = (product.price * factor).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )

        if commit:
            product.save()
            self.save_m2m()
        return product