from django.db import models


class Course(models.Model):
    LEVEL_CHOICES = [
        ("basic", "Начальный"),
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
        default="basic",
    )
    is_open = models.BooleanField("Набор открыт", default=True)
    start_date = models.DateField("Дата старта", null=True, blank=True)
    notes = models.CharField("Примечание", max_length=200, null=True, blank=True)
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курсы"
        ordering = ["title"]

    def __str__(self):
        return self.title