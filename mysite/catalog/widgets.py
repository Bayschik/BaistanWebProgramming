from django import forms


class SuffixInput(forms.NumberInput):
    """Числовое поле с подписью справа (единица измерения)."""

    template_name = "catalog/widgets/suffix_input.html"

    def __init__(self, suffix="", input_type="number", attrs=None):
        self.suffix = suffix
        super().__init__(attrs)
        self.input_type = input_type

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["suffix"] = self.suffix
        return context
