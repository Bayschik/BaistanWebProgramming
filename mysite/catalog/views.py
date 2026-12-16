from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from .models import Product
from .forms import ProductForm
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

SORT_CHOICES = {
    "name": "По названию",
    "price": "Сначала дешёвые",
    "-price": "Сначала дорогие",
}


@login_required
@permission_required("catalog.view_product", raise_exception=True)
def product_list(request):
    products = Product.objects.select_related("brand").prefetch_related("tags")

    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    in_stock = request.GET.get("in_stock")
    sort = request.GET.get("sort", "name")

    if q:
        products = products.filter(
            Q(name__contains=q) | Q(description__contains=q)
        )
    if category in dict(Product.CATEGORY_CHOICES):
        products = products.filter(category=category)
    if in_stock:
        products = products.filter(in_stock=True)
    if sort not in SORT_CHOICES:
        sort = "name"
    products = products.order_by(sort)

    context = {
        "title": "Каталог",
        "products": products,
        "q": q,
        "category": category,
        "in_stock": bool(in_stock),
        "sort": sort,
        "categories": Product.CATEGORY_CHOICES,
        "sort_choices": SORT_CHOICES.items(),
    }
    return render(request, "catalog/product_list.html", context)


@login_required
@permission_required("catalog.view_product", raise_exception=True)
def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("brand", "author").prefetch_related("tags"), pk=pk)
    return render(request, "catalog/product_detail.html", {"product": product})


def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        return redirect("catalog:list")
    return render(request, "catalog/product_confirm_delete.html", {"product": product})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "catalog/product_detail.html",
                  {"product": product})

@login_required
@permission_required("catalog.delete_product", raise_exception=True)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        name = product.name
        product.delete()
        messages.success(request, f"Товар «{name}» удалён.")
        return redirect("catalog:list")
    return render(request, "catalog/product_confirm_delete.html",
                  {"product": product})


# def product_create(request):
#     if request.method == "POST":
#         cleaned, errors = clean_product_data(request.POST)
#         if not errors:
#             product = Product.objects.create(**cleaned)
#             messages.success(request, f"Товар «{product.name}» добавлен.")
#             return redirect("catalog:detail", pk=product.pk)
#         return render_form(request, "Новый товар", request.POST, errors)
#     initial = {"category": "accessories", "in_stock": "on"}
#     return render_form(request, "Новый товар", initial)
#
#
# def product_update(request, pk):
#     product = get_object_or_404(Product, pk=pk)
#     if request.method == "POST":
#         cleaned, errors = clean_product_data(request.POST)
#         if not errors:
#             for field, value in cleaned.items():
#                 setattr(product, field, value)
#             product.save()
#             messages.success(request, f"Товар «{product.name}» сохранён.")
#             return redirect("catalog:detail", pk=product.pk)
#         return render_form(request, "Редактирование", request.POST, errors)
#     values = {
#         "name": product.name,
#         "description": product.description,
#         "price": product.price,
#         "old_price": product.old_price if product.old_price is not None else "",
#         "category": product.category,
#         "in_stock": "on" if product.in_stock else "",
#     }
#     return render_form(request, "Редактирование", values)


# def render_form(request, title, values, errors=None):
#     return render(request, "catalog/product_form.html", {
#         "title": title,
#         "values": values,
#         "errors": errors or {},
#         "categories": Product.CATEGORY_CHOICES,
#     })


# def parse_price(raw, required=True):
#     """Возвращает (значение, текст ошибки)."""
#     raw = raw.strip().replace(",", ".")
#     if not raw:
#         return None, ("Введите цену." if required else None)
#     try:
#         value = Decimal(raw)
#     except InvalidOperation:
#         return None, "Введите число."
#     if not value.is_finite():
#         return None, "Введите число."
#     if value < 0:
#         return None, "Цена не может быть отрицательной."
#     if value >= 10**8:
#         return None, "Слишком большая цена."
#     if value.as_tuple().exponent < -2:
#         return None, "Не больше двух знаков после запятой."
#     return value, None

# def clean_product_data(data):
#     """Проверяет данные формы. Возвращает (очищенные данные, ошибки)."""
#     errors = {}
#     name = data.get("name", "").strip()
#     if not name:
#         errors["name"] = "Введите название."
#     elif len(name) > 100:
#         errors["name"] = "Не больше 100 символов."
#     elif name.isdigit():
#         errors["name"] = "Название не может состоять только из цифр."
#
#     price, error = parse_price(data.get("price", ""))
#     if error:
#         errors["price"] = error
#
#     old_price, error = parse_price(data.get("old_price", ""), required=False)
#     if error:
#         errors["old_price"] = error
#
#     category = data.get("category", "")
#     if category not in dict(Product.CATEGORY_CHOICES):
#         errors["category"] = "Выберите категорию из списка."
#     elif category == "laptops" and price is not None and price < Decimal("10000"):
#         errors["price"] = "Для ноутбуков цена не меньше 10000."
#
#     cleaned = {
#         "name": name,
#         "description": data.get("description", "").strip(),
#         "price": price,
#         "old_price": old_price,
#         "category": category,
#         "in_stock": data.get("in_stock") == "on",
#     }
#     return cleaned, errors

def product_clear(request):
    out_of_stock = Product.objects.filter(in_stock=False)
    if request.method == "POST":
        count, _ = out_of_stock.delete()
        messages.success(request, f"Удалено товаров: {count}.")
        return redirect("catalog:list")
    return render(request, "catalog/product_confirm_clear.html", {
        "products": out_of_stock,
        "count": out_of_stock.count(),
    })


@login_required
@permission_required("catalog.add_product", raise_exception=True)
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)  # объект ещё не записан в базу
            product.author = request.user  # поле вне формы
            product.save()
            form.save_m2m()  # метки сохраняются отдельно
            messages.success(request, f"Товар «{product.name}» добавлен.")
            return redirect("catalog:detail", pk=product.pk)
    else:
        form = ProductForm()
    return render(request, "catalog/product_form.html",
                  {"form": form, "title": "Новый товар"})


@login_required
@permission_required("catalog.change_product", raise_exception=True)
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if product.author != request.user and not request.user.is_superuser:
        raise PermissionDenied

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect("catalog:detail", pk=product.pk)
    else:
        form = ProductForm(instance=product)

    # Обязательный return для GET и для случая, когда POST-форма невалидна
    return render(request, "catalog/product_form.html", {"form": form})

@login_required
def my_products(request):
    products = (
        request.user.products.select_related("brand")
        .prefetch_related("tags")
    )
    return render(
        request,
        "catalog/my_products.html",
        {
            "products": products,
            "total": products.count(),
        },
    )