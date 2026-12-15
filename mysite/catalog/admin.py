
from django.contrib import admin, messages
from django.db.models import F
from decimal import Decimal

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    # Столбцы таблицы
    list_display = (
        "name",
        "category",
        "price",
        "old_price",
        "in_stock",
        "name_length",
        "created_at",
    )

    # По клику на название открывается товар
    list_display_links = ("name",)

    # Фильтры
    list_filter = ("category",)

    # Поиск
    search_fields = ("name", "description")

    # Сортировка
    ordering = ("category", "name")

    # Количество товаров на странице
    list_per_page = 20

    # Редактирование прямо в списке
    list_editable = ("in_stock",)

    # Навигация по датам
    date_hierarchy = "created_at"

    # Поле только для чтения
    readonly_fields = ("created_at",)

    # Группировка полей формы
    fieldsets = (
        ("Основная информация", {
            "fields": ("name", "category", "description")
        }),

        ("Цена и наличие", {
            "fields": ("price", "old_price", "in_stock")
        }),

        ("Служебная информация", {
            "fields": ("created_at",),
            "classes": ("collapse",)
        }),
    )

    # Вариант 4: вычисляемый столбец
    @admin.display(description="Длина названия")
    def name_length(self, obj):
        return len(obj.name)

    # Собственное действие
    actions = ["set_old_price"]

    @admin.action(
        description="Назначить старую цену (+20%%)",
        permissions=["change"]
    )
    def set_old_price(self, request, queryset):

        updated = queryset.update(
            old_price=F("price") * Decimal("1.20")
        )

        self.message_user(
            request,
            f"Старая цена назначена для товаров: {updated}",
            messages.SUCCESS
        )
