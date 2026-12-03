from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Product

SORT_CHOICES = {
    "name": "По названию",
    "price": "Сначала дешёвые",
    "-price": "Сначала дорогие",
}


def product_list(request):
    products = Product.objects.all()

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


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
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


def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        return redirect("catalog:list")
    return render(request, "catalog/product_confirm_delete.html",
                  {"product": product})
