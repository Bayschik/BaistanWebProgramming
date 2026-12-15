import re
from django.core.exceptions import ValidationError


def validate_not_only_digits(value):
    if value.isdigit():
        raise ValidationError("Название не может состоять только из цифр.")


def validate_no_repeated_chars(value):
    if re.search(r"(.)\1{3,}", value):
        raise ValidationError(
            "В названии не должно быть более трёх одинаковых символов подряд."
        )