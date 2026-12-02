from decimal import Decimal, ROUND_HALF_UP
from django.db import models


class Course(models.Model):
    LEVEL_CHOICES = [
        ("beginner", "Начальный"),
        ("intermediate", "Средний"),
        ("advanced", "Продвинутый"),
    ]

    title = models.CharField("Название", max_length=150)
    teacher = models.CharField("Преподаватель", max_length=100)
    hours = models.PositiveIntegerField("Часов")
    price = models.DecimalField("Цена", max_digits=8, decimal_places=2)
    level = models.CharField(
        "Уровень",
        max_length=20,
        choices=LEVEL_CHOICES,
        default="beginner",
    )
    is_open = models.BooleanField("Набор открыт", default=True)
    start_date = models.DateField("Дата старта", null=True, blank=True)

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курсы"
        ordering = ["title"]

    def __str__(self):
        return self.title

    def price_with_vat(self, vat_rate=Decimal("0.12")):
        total = self.price * (Decimal("1.00") + vat_rate)
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)