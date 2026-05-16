# accounts/utils.py
import requests
from django.conf import settings


def send_otp_sms(phone, code):
    api_key = getattr(settings, 'KAVENEGAR_API_KEY', '')

    # اگر API Key تنظیم نشده باشد، کد را در کنسول چاپ می‌کنیم (برای تست لوکال)
    if not api_key:
        print(f"\n{'=' * 40}\n📱 MOCK SMS - Phone: {phone} | Code: {code}\n{'=' * 40}\n")
        return True

    # استفاده از الگوی Verify کاوه نگار (توصیه شده برای ارسال سریع OTP)
    # باید یک قالب در پنل کاوه نگار بسازید. نام قالب را جایگزین 'verify_template' کنید.
    url = f"https://api.kavenegar.com/v1/{api_key}/verify/lookup.json"
    data = {
        'receptor': phone,
        'token': code,
        'template': 'verify_template'  # نام قالب خود را در پنل کاوه نگار جایگزین کنید
    }

    try:
        response = requests.post(url, data=data, timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException as e:
        print(f"Kavenegar Error: {e}")
        return False