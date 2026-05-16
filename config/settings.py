from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-change-me')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = ['*']

INSTALLED_APPS =[
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # اضافه کردن ماژول ارتباط با S3 آروان کلود
    'storages',
    
    'accounts',
    'chat',
]

MIDDLEWARE =[
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES =[
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS':[BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors':[
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS =[
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fa-ir'
TIME_ZONE = 'Asia/Tehran'
USE_I18N = True
USE_TZ = True

# ==========================================
# FILE STORAGE & ARVANCLOUD S3 CONFIGURATION
# ==========================================
USE_ARVANCLOUD = os.getenv('USE_ARVANCLOUD', 'True').lower() == 'true'

if USE_ARVANCLOUD:
    AWS_ACCESS_KEY_ID = os.getenv('ARVAN_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('ARVAN_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = os.getenv('ARVAN_BUCKET_NAME')
    AWS_S3_ENDPOINT_URL = os.getenv('ARVAN_ENDPOINT_URL', 'https://s3.ir-thr-at1.arvanstorage.com')
    AWS_S3_REGION_NAME = 'ir-thr-at1'

    # تنظیمات ضروری برای ابر آروان
    AWS_S3_ADDRESSING_STYLE = "virtual"
    AWS_S3_SIGNATURE_VERSION = 's3v4'
    AWS_DEFAULT_ACL = 'public-read'
    AWS_S3_FILE_OVERWRITE = False

    STORAGES = {
        "default": {
            "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
else:
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'chat:chat_home'
LOGOUT_REDIRECT_URL = 'accounts:login'

# OpenAI Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')

# Claude (Anthropic) Configuration
CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')

# آیا عکس‌ها به صورت Base64 به API ارسال شوند؟ (پیش‌فرض True)
AI_VISION_USE_BASE64 = os.getenv('AI_VISION_USE_BASE64', 'True').lower() == 'true'

# پسوندهای مجاز برای عکس‌ها (ارسال به عنوان تصویر به هوش مصنوعی)
SUPPORTED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png']

# پسوندهای مجاز برای فایل‌های متنی و کد (جهت استخراج متن و ارسال به هوش مصنوعی)
SUPPORTED_DOCUMENT_EXTENSIONS =[
    'txt', 'md', 'csv', 'json', 'xml', 'yaml', 'yml',
    'py', 'js', 'ts', 'html', 'css', 'java', 'c', 'cpp', 'cs',
    'go', 'rs', 'php', 'rb', 'sh', 'sql'
]