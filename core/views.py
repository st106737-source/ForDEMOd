from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import User, Bid, PaymentType, BidStatus


def index(request):
    return HttpResponse(render(request, "index.html"))


import re

def registration(request):
    if request.method == "POST":
        form_data = request.POST
        errors = {}

        login_str = form_data.get("login", "")
        if not login_str or len(login_str) < 6 or not re.match(r"^[a-zA-Z0-9_-]+$", login_str):
            errors["login"] = "Логин должен быть не менее 6 символов и содержать только латиницу, цифры, дефис или подчеркивание."
        elif User.objects.filter(username=login_str).exists():
            errors["login"] = "Пользователь с таким логином уже существует."

        password = form_data.get("password", "")
        if not password or len(password) < 8:
            errors["password"] = "Пароль должен содержать минимум 8 символов."

        fullname = form_data.get("fullname", "")
        if not fullname or not re.match(r"^[А-Яа-яЁё\s\-]+$", fullname):
            errors["fullname"] = "ФИО должно содержать только символы кириллицы, дефис и пробелы."

        email = form_data.get("email", "")
        if not email or "@" not in email:
            errors["email"] = "Введите корректный email."

        phone = form_data.get("phone", "")
        if not phone or not re.match(r"^8\(\d{3}\)\d{3}-\d{2}-\d{2}$", phone):
            errors["phone"] = "Телефон должен быть в формате 8(XXX)XXX-XX-XX."

        if errors:
            return render(request, "registration.html", {"errors": errors, "data": form_data})

        new_user = User(username=login_str, email=email, fio=fullname, tel=phone)
        new_user.set_password(password)
        new_user.save()

        messages.success(request, "Вы успешно зарегистрировались!")
        return redirect("login")

    return render(request, "registration.html")


def login_view(request):
    if request.method == "POST":
        form_data = request.POST
        errors = {}

        user_login = form_data.get("login", "")
        if not user_login:
            errors["login"] = "Не указан логин"

        password = form_data.get("password", "")
        if not password:
            errors["password"] = "Не указан пароль"

        if errors:
            return render(request, "login.html", {"errors": errors, "data": form_data})

        user = authenticate(username=user_login, password=password)
        if user is None:
            errors["login"] = "Пользователь не найден или пароль неверен"
            return render(request, "login.html", {"errors": errors, "data": form_data})

        login(request, user)
        return redirect("bids")

    return render(request, "login.html")

    return HttpResponse(render(request, "login.html"))


def logout_view(request):
    logout(request)
    return redirect("index")


@login_required
def bids(request):
    bids = []

    current_user = User.objects.filter(id=request.user.pk).first()
    if current_user is not None:
        bids = (
            Bid.objects.select_related("user", "payment_type")
            .filter(user=current_user)
            .all()
        )

    return HttpResponse(render(request, "bids.html", {"bids": bids}))


@login_required
def make_bid(request):
    if request.method == "POST":
        form = request.POST
        errors = {}

        name = form.get("name", "")
        if not name:
            errors["name"] = "Не указано название курса"

        start_date = form.get("start_date", "")
        if not start_date or not re.match(r"^\d{2}\.\d{2}\.\d{4}$", start_date):
            errors["start_date"] = "Не указана или неверный формат даты начала обучения (ДД.ММ.ГГГГ)"

        payment_type_id = form.get("payment_type")
        if not payment_type_id:
            errors["payment_type"] = "Не выбран способ оплаты"

        if errors:
            payment_types = PaymentType.objects.all().values()
            return render(request, "make_bid.html", {"payment_types": payment_types, "errors": errors, "data": form})

        payment_type = PaymentType.objects.filter(id=payment_type_id).first()
        user = User.objects.filter(id=request.user.pk).first()
        status_created = BidStatus.objects.filter(id=1).first()

        # convert date DD.MM.YYYY to YYYY-MM-DD for saving
        from datetime import datetime
        try:
            db_date = datetime.strptime(start_date, "%d.%m.%Y").date()
        except ValueError:
            errors["start_date"] = "Некорректная дата"
            payment_types = PaymentType.objects.all().values()
            return render(request, "make_bid.html", {"payment_types": payment_types, "errors": errors, "data": form})

        bid = Bid(
            user=user,
            course_name=name,
            start_date=db_date,
            payment_type=payment_type,
            status=status_created,
        )
        bid.save()

        messages.success(request, "Заявка успешно создана")
        return redirect("make_bid")

    payment_types = PaymentType.objects.all().values()
    return render(request, "make_bid.html", {"payment_types": payment_types})

@login_required
def leave_review(request, bid_id):
    if request.method == "POST":
        bid = Bid.objects.filter(id=bid_id, user=request.user).first()
        if bid and bid.status.caption == "Обучение завершено":
            review_text = request.POST.get("review", "")
            if review_text:
                bid.review = review_text
                bid.save()
                messages.success(request, "Отзыв успешно сохранен.")
        return redirect("bids")
    return redirect("bids")

