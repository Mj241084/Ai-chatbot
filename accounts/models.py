# accounts/models.py
from django.db import models
from django.utils import timezone

class TempCode(models.Model):
    class CodeTarget(models.TextChoices):
        REGISTER = 'ثبت نام'
        LOGIN = 'ورود'
        PASSWORD_RESET = 'فراموشی رمز'

    class Sender(models.TextChoices):
        EMAIL = "ایمیل"
        SMS = "پیامک"

    code = models.CharField(max_length=6)
    phone = models.CharField(max_length=11)
    sender_type = models.CharField(choices=Sender.choices, default=Sender.SMS)
    target = models.CharField(choices=CodeTarget.choices, default=CodeTarget.LOGIN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def is_valid(self):
        # کد فقط ۲ دقیقه اعتبار دارد
        return (timezone.now() - self.created_at).total_seconds() < 120