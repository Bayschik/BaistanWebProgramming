from django.db import models
from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    CATEGORY_CHOICES = [
        ("laptops", "Ноутбуки"),
        ("phones", "Смартфоны"),
        ("accessories", "Аксессуары"),
    ]

    name = models.CharField("Название", max_length=100)
    description = models.TextField("Описание", blank=True)
    old_price = models.DecimalField(
        "Старая цена", max_digits=10, decimal_places=2,
        null=True, blank=True
    )
    price = models.DecimalField(
        "Цена", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    category = models.CharField(
        "Категория", max_length=20,
        choices=CATEGORY_CHOICES, default="accessories",
    )
    in_stock = models.BooleanField("В наличии", default=True)
    created_at = models.DateTimeField(
        "Дата добавления", auto_now_add=True
    )

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["name"]

    def __str__(self):
        return self.name