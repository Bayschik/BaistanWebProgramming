from django.core.validators import MinValueValidator
from django.db import models
from django.conf import settings

class Brand(models.Model):
    name = models.CharField("Название", max_length=50, unique=True)

    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "Бренды"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField("Метка", max_length=30, unique=True)

    class Meta:
        verbose_name = "Метка"
        verbose_name_plural = "Метки"
        ordering = ["name"]

    def __str__(self):
        return self.name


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
    brand = models.ForeignKey(
        Brand, verbose_name="Бренд", on_delete=models.PROTECT,
        null=True, blank=True, related_name="products",
    )
    in_stock = models.BooleanField("В наличии", default=True)
    created_at = models.DateTimeField(
        "Дата добавления", auto_now_add=True
    )

    tags = models.ManyToManyField(
        Tag, verbose_name="Метки", blank=True, related_name="products",
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Автор",
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="products", editable=False,
    )

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProductDetails(models.Model):
    product = models.OneToOneField(
        Product, on_delete=models.CASCADE, related_name="details",
    )
    weight_kg = models.DecimalField(
        "Вес, кг", max_digits=5, decimal_places=2, null=True, blank=True,
    )
    warranty_months = models.PositiveSmallIntegerField("Гарантия, мес.", default=12)

    def __str__(self):
        return f"Характеристики: {self.product}"
