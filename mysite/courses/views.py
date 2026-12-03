from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Course

SORT_CHOICES = {
    "title": "По названию",
    "price": "Сначала дешевле",
    "-price": "Сначала дороже",
    "-hours": "Больше часов",
}


def _parse_int(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except ValueError:
        return None


def course_list(request):
    courses = Course.objects.filter(is_active=True)

    q = request.GET.get("q", "").strip()
    level = request.GET.get("level", "")
    is_open = request.GET.get("is_open")
    min_hours = _parse_int(request.GET.get("min"))
    max_hours = _parse_int(request.GET.get("max"))
    sort = request.GET.get("sort", "title")

    if q:
        courses = courses.filter(
            Q(title__contains=q) | Q(teacher__contains=q)
        )
    if level in dict(Course.LEVEL_CHOICES):
        courses = courses.filter(level=level)
    if is_open:
        courses = courses.filter(is_open=True)
    if min_hours is not None:
        courses = courses.filter(hours__gte=min_hours)
    if max_hours is not None:
        courses = courses.filter(hours__lte=max_hours)
    if sort not in SORT_CHOICES:
        sort = "title"

    courses = courses.order_by(sort)
    stats = courses.aggregate(total_count=Count("id"), avg_price=Avg("price"))

    context = {
        "title": "Курсы",
        "courses": courses,
        "q": q,
        "level": level,
        "is_open": bool(is_open),
        "min_hours": "" if min_hours is None else min_hours,
        "max_hours": "" if max_hours is None else max_hours,
        "sort": sort,
        "levels": Course.LEVEL_CHOICES,
        "sort_choices": SORT_CHOICES.items(),
        "stats": stats,
    }
    return render(request, "courses/course_list.html", context)


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    return render(request, "courses/course_detail.html", {"course": course})


def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    if request.method == "POST":
        course.is_active = False
        course.save(update_fields=["is_active"])
        return redirect("courses:list")
    return render(request, "courses/course_confirm_delete.html", {"course": course})