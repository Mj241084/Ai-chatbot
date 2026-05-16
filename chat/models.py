from django.conf import settings
from django.db import models
from django.utils.text import slugify
import uuid


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class AIModel(TimeStampedModel):
    name = models.CharField(
        max_length=150,
        verbose_name='نام نمایشی',
        help_text='نامی که در رابط کاربری به کاربر نمایش داده می‌شود. مثال: GPT OSS 120B'
    )
    slug = models.SlugField(
        max_length=180,
        unique=True,
        blank=True,
        verbose_name='اسلاگ',
        help_text='برای ساخت لینک و شناسایی داخلی استفاده می‌شود. در صورت خالی بودن خودکار ساخته می‌شود.'
    )
    provider_model_id = models.CharField(
        max_length=180,
        unique=True,
        verbose_name='شناسه مدل در API',
        help_text='شناسه دقیق مدل. مثال: gpt-4o یا llama-3.1-70b'
    )
    description = models.TextField(
        blank=True,
        verbose_name='توضیح',
        help_text='توضیح کوتاه درباره کاربرد این مدل.'
    )
    system_prompt = models.TextField(
        blank=True,
        verbose_name='پرامپت سیستمی',
    )
    temperature = models.FloatField(
        default=0.7,
        verbose_name='دما',
    )
    
    # === فیلدهای مربوط به محدودیت توکن ===
    max_input_tokens = models.PositiveIntegerField(
        default=4096,
        verbose_name='حداکثر توکن ورودی',
        help_text='حداکثر ظرفیت کانتکست (Context Window) برای این مدل.'
    )
    max_output_tokens = models.PositiveIntegerField(
        default=2048,
        verbose_name='حداکثر توکن خروجی',
    )

    # === قابلیت‌های چندرسانه‌ای (Multimodal) ===
    supports_vision = models.BooleanField(
        default=False,
        verbose_name='پشتیبانی از تصویر',
        help_text='اگر فعال باشد، کاربر می‌تواند عکس آپلود کند.'
    )
    supports_documents = models.BooleanField(
        default=False,
        verbose_name='پشتیبانی از سند و فایل',
        help_text='اگر فعال باشد، کاربر می‌تواند فایل‌های PDF، TXT و... آپلود کند.'
    )

    # === ابزارهای جانبی ===
    supports_reasoning = models.BooleanField(
        default=False,
        verbose_name='پشتیبانی از تفکر عمیق (Reasoning)',
    )
    reasoning_effort = models.CharField(
        max_length=20,
        blank=True,
        choices=[('','پیش‌فرض'), ('low','low'), ('medium','medium'), ('high','high')],
        verbose_name='شدت reasoning',
    )
    supports_search = models.BooleanField(
        default=False,
        verbose_name='پشتیبانی از جستجو در وب',
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال',
    )
    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name='ترتیب نمایش',
    )

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'مدل هوش مصنوعی'
        verbose_name_plural = 'مدل‌های هوش مصنوعی'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.provider_model_id)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.name} ({self.provider_model_id})'


class Conversation(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='conversations')
    model = models.ForeignKey(AIModel, on_delete=models.PROTECT, related_name='conversations')
    title = models.CharField(max_length=255, default='گفت‌وگوی جدید', verbose_name='عنوان')

    class Meta:
        ordering =['-updated_at']
        verbose_name = 'گفتگو'
        verbose_name_plural = 'گفتگوها'

    def __str__(self):
        return self.title

    def auto_set_title_from_text(self, text: str):
        cleaned = ' '.join((text or '').strip().split())
        if not cleaned:
            return
        title = ' '.join(cleaned.split()[:8])
        if len(cleaned) > 60:
            title = cleaned[:57].rstrip() + '...'
        self.title = title or 'گفت‌وگوی جدید'
        self.save(update_fields=['title', 'updated_at'])


class Message(TimeStampedModel):
    ROLE_CHOICES =[
        ('system', 'system'),
        ('user', 'user'),
        ('assistant', 'assistant'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    
    # وقتی پیام فقط حاوی عکس باشد، متن می‌تواند خالی باشد
    content = models.TextField(verbose_name='متن پیام', blank=True)
    edited_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان ویرایش')
    
    # ثبت میزان مصرف توکن برای مدیریت هزینه‌ها (اختیاری اما در پروداکشن به شدت نیاز است)
    input_tokens_used = models.PositiveIntegerField(null=True, blank=True, verbose_name='توکن‌های ورودی مصرف شده')
    output_tokens_used = models.PositiveIntegerField(null=True, blank=True, verbose_name='توکن‌های خروجی مصرف شده')

    class Meta:
        ordering =['created_at', 'id']
        verbose_name = 'پیام'
        verbose_name_plural = 'پیام‌ها'

    def __str__(self):
        return f'{self.role}: {self.content[:40]}'


class Attachment(TimeStampedModel):
    class FileType(models.TextChoices):
        IMAGE = 'image', 'تصویر'
        DOCUMENT = 'document', 'سند (PDF/TXT/DOC)'
        OTHER = 'other', 'سایر'

    # استفاده از UUID برای جلوگیری از افشای تعداد فایل‌ها در سیستم و امنیت بالاتر در فرانت‌اند
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # کاربری که فایل را آپلود کرده (مهم برای جلوگیری از متصل کردن فایل دیگران به پیام خود)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attachments')
    
    # اگر null باشد، یعنی فایل آپلود شده اما هنوز پیامی با آن ارسال نشده (Orphan File)
    message = models.ForeignKey(Message, on_delete=models.SET_NULL, null=True, blank=True, related_name='attachments', verbose_name='پیام مرتبط')
    
    # ذخیره در پوشه‌بندی مرتب
    file = models.FileField(upload_to='chat_attachments/%Y/%m/', verbose_name='فایل')
    
    file_name = models.CharField(max_length=255, verbose_name='نام اصلی فایل')
    file_size = models.PositiveIntegerField(default=0, verbose_name='حجم فایل (بایت)')
    file_type = models.CharField(max_length=15, choices=FileType.choices, default=FileType.OTHER, verbose_name='نوع فایل')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'پیوست'
        verbose_name_plural = 'پیوست‌ها'

    def __str__(self):
        return f'{self.file_name} ({self.get_file_type_display()})'


class Report(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports')
    conversation = models.ForeignKey(Conversation, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField(verbose_name='توضیحات مشکل')
    is_resolved = models.BooleanField(default=False, verbose_name='بررسی شده')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'گزارش مشکل'
        verbose_name_plural = 'گزارش‌های مشکلات'

    def __str__(self):
        return f'گزارش از {self.user.username} - {"حل شده" if self.is_resolved else "در انتظار"}'