# Django AI Chatbot

یک پروژه کامل جنگو برای ساخت چت‌بات شبیه ChatGPT / Claude / DeepSeek با اتصال به **OpenAI** و **Claude (Anthropic)** و ذخیره‌سازی روی **ArvanCloud**.

## 🌟 ویژگی‌های اصلی

### احراز هویت
- ثبت‌نام با **نام، نام کاربری و رمز عبور**
- لاگین با **نام کاربری و رمز عبور**
- صفحه تأیید ایمیل

### چت
- رابط کاربری چت‌محور با سایدبار گفتگوها
- انتخاب مدل هوش مصنوعی (OpenAI، Claude) برای هر گفتگو
- تعریف و مدیریت مدل‌ها از پنل ادمین
- عنوان خودکار برای گفتگو از روی اولین پیام کاربر
- ویرایش عنوان گفتگو
- حذف گفتگو
- ارسال پیام با AJAX
- ویرایش پیام کاربر و بازتولید پاسخ
- حذف پیام
- ذخیره کامل گفتگوها در دیتابیس

### ذخیره‌سازی
- پشتیبانی از **ArvanCloud S3** برای فایل‌های رسانه
- تنظیمات محلی پیش‌فرض (SQLite)

### رابط کاربری
- رابط کاربری بهبود یافته با حالت روشن/تیره
- استفاده از آیکون‌های SVG sprite داخل static
- مودال‌ها و نوتیفیکیشن‌های سفارشی
- رندر امن و کامل Markdown برای پاسخ‌های دستیار
- پشتیبانی از تصویر و فایل‌های متنی

## 📋 پیش‌نیاز

- **Python 3.10+**
- **pip** یا **poetry**
- **API Keys**: OpenAI و/یا Claude

## 🚀 راه‌اندازی سریع

### 1. کلون کردن پروژه
```bash
git clone https://github.com/Mj241084/Ai-chatbot.git
cd Ai-chatbot
```

### 2. ایجاد محیط مجازی
```bash
python -m venv .venv
```

### 3. فعال‌سازی محیط مجازی
**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 4. نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### 5. تنظیم متغیرهای محیطی
```bash
cp .env.example .env
```

سپس فایل `.env` را ویرایش کنید و مقادیر زیر را قرار دهید:
- `SECRET_KEY` - کلید محرمانه جنگو
- `OPENAI_API_KEY` - کلید API OpenAI
- `CLAUDE_API_KEY` - کلید API Claude (Anthropic)

**برای ArvanCloud:**
- `USE_ARVANCLOUD=True`
- `ARVAN_ACCESS_KEY_ID` - کلید دسترسی
- `ARVAN_SECRET_ACCESS_KEY` - کلید محرمانه
- `ARVAN_BUCKET_NAME` - نام bucket
- `ARVAN_ENDPOINT_URL` - Endpoint URL

### 6. مهاجرت دیتابیس
```bash
python manage.py migrate
```

### 7. ایجاد ادمین
```bash
python manage.py createsuperuser
```

### 8. اجرای سرور
```bash
python manage.py runserver
```

سپس وارد شوید:
- **صفحه اصلی**: `http://127.0.0.1:8000/`
- **پنل ادمین**: `http://127.0.0.1:8000/admin/`

## 📦 وابستگی‌ها

```
Django>=5.2,<5.3
python-dotenv>=1.0.0
Markdown>=3.7
bleach>=6.1.0
django-storages>=1.14.0
boto3>=1.28.0
gunicorn>=21.0.0
openai>=1.0.0
anthropic>=0.25.0
```

## 🏗️ ساختار پروژه

```
.
├── accounts/              # ماژول احراز هویت
│   ├── views.py
│   ├── forms.py
│   └── models.py
├── chat/                  # ماژول چت
│   ├── views.py
│   ├── models.py
│   ├── services.py
│   └── forms.py
├── config/                # تنظیمات پروژه
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── templates/             # قالب‌های HTML
├── static/                # فایل‌های استاتیک
├── media/                 # فایل‌های آپلود شده
└── manage.py
```

## 🔧 تنظیمات اضافی

### ArvanCloud S3 Storage
برای استفاده از ArvanCloud برای ذخیره فایل‌های رسانه:

```env
USE_ARVANCLOUD=True
ARVAN_ACCESS_KEY_ID=your-arvan-access-key
ARVAN_SECRET_ACCESS_KEY=your-arvan-secret-key
ARVAN_BUCKET_NAME=your-bucket-name
ARVAN_ENDPOINT_URL=https://s3.ir-thr-at1.arvanstorage.com
```

### مدل‌های هوش مصنوعی
سرویس‌های پشتیبانی شده:
- **OpenAI** - GPT-4, GPT-3.5 و دیگر مدل‌ها
- **Claude** - Claude 3 و نسخه‌های بعدی

## 📝 مجوز

MIT License - [LICENSE](LICENSE)

## 🤝 مشارکت

مشارکت‌های شما خوش‌آمد است!

1. Fork کنید
2. یک branch ایجاد کنید (`git checkout -b feature/AmazingFeature`)
3. Commit کنید (`git commit -m 'Add AmazingFeature'`)
4. Push کنید (`git push origin feature/AmazingFeature`)
5. Pull Request باز کنید

## 📧 تماس

برای سوالات، لطفاً یک Issue باز کنید.

## ⭐ نشانی‌گذاری

اگر این پروژه برایتان مفید بود، ستاره بدهید! ⭐
