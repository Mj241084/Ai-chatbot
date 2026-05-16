# accounts/views.py
import random
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.views import LogoutView
from django.shortcuts import redirect, render
from django.contrib import messages
from .forms import PhoneForm, VerifyCodeForm, RegisterNameForm
from .models import TempCode
from .utils import send_otp_sms


class UserLogoutView(LogoutView):
    pass


def request_code_view(request):
    if request.user.is_authenticated:
        return redirect('chat:chat_home')
    form = PhoneForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        phone = form.cleaned_data.get('phone')
        code = str(random.randint(100000, 999999))
        TempCode.objects.create(
            phone=phone,
            code=code,
            sender_type=TempCode.Sender.SMS,
            target=TempCode.CodeTarget.LOGIN
        )
        send_otp_sms(phone, code)
        request.session['auth_phone'] = phone
        return redirect('accounts:verify_code')
    return render(request, 'accounts/login.html', {'form': form})


def verify_code_view(request):
    if request.user.is_authenticated:
        return redirect('chat:chat_home')

    phone = request.session.get('auth_phone')
    if not phone:
        return redirect('accounts:login')

    form = VerifyCodeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        code = form.cleaned_data.get('code')
        temp_code = TempCode.objects.filter(phone=phone).first()

        if temp_code and temp_code.code == code:
            if temp_code.is_valid():

                TempCode.objects.filter(phone=phone).delete()


                user = User.objects.filter(username=phone).first()
                if user:
                    login(request, user)
                    del request.session['auth_phone']
                    return redirect('chat:chat_home')
                else:
                    return redirect('accounts:register_name')
            else:
                form.add_error('code', 'کد تایید منقضی شده است.')
        else:
            form.add_error('code', 'کد تایید اشتباه است.')

    return render(request, 'accounts/verify.html', {'form': form, 'phone': phone})


def register_name_view(request):
    if request.user.is_authenticated:
        return redirect('chat:chat_home')

    phone = request.session.get('auth_phone')
    if not phone:
        return redirect('accounts:login')

    # در صورتی که کاربر با این شماره از قبل وجود داشت، دیگر نباید نام بگیرد
    if User.objects.filter(username=phone).exists():
        return redirect('accounts:login')

    form = RegisterNameForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        first_name = form.cleaned_data.get('first_name')

        # ایجاد کاربر جدید (شماره موبایل به عنوان username)
        user = User.objects.create_user(username=phone, first_name=first_name)

        # لاگین
        login(request, user)
        del request.session['auth_phone']
        return redirect('chat:chat_home')

    return render(request, 'accounts/register.html', {'form': form})