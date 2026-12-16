from django.contrib import admin, messages
from django.db.models import F
from decimal import Decimal
from django.contrib import admin, messages
from django.db.models import Count
from .models import Brand, Product, ProductDetails, Tag

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "product_count")
    search_fields = ("name",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(n_products=Count("products"))

    @admin.display(description="Товаров", ordering="n_products")
    def product_count(self, obj):
        return obj.n_products


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ("name",)


class ProductDetailsInline(admin.StackedInline):
    model = ProductDetails
    extra = 0

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    # Столбцы таблицы
    list_display = ("name", "brand", "category", "price", "in_stock", "created_at")
    list_select_related = ("brand",)
    inlines = [ProductDetailsInline]
    filter_horizontal = ("tags",)
    list_filter = ("brand", "category", "in_stock", "created_at")
    search_fields = ("name", "description")
    fieldsets = (
        ("Основное", {"fields": ("name", "category", "brand", "tags", "description")}),
        ("Цена и наличие", {"fields": ("price", "old_price", "in_stock")}),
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
