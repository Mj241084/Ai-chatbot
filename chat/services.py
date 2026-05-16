import base64
import mimetypes
from django.conf import settings
from openai import AsyncOpenAI
from asgiref.sync import sync_to_async
from .models import Message


class AIProviderConfigurationError(Exception):
    pass


class AIProviderResponseError(Exception):
    pass


@sync_to_async
def get_payload_and_config(conversation):
    payload = []
    model = conversation.model

    # خواندن وضعیت Base64 از تنظیمات
    use_base64 = getattr(settings, 'AI_VISION_USE_BASE64', True)

    if model.system_prompt:
        payload.append({'role': 'system', 'content': model.system_prompt})

    # گرفتن پیام‌ها همراه با اتچمنت‌ها برای جلوگیری از N+1 Query
    messages = conversation.messages.prefetch_related('attachments').order_by('created_at', 'id')

    for msg in messages:
        attachments = list(msg.attachments.all())

        # ۱. استخراج محتوا از فایل‌های متنی و اسناد (مانند txt, md, csv, py و ...)
        extracted_text = ""
        for att in attachments:
            if att.file_type == 'document' and att.file:
                try:
                    # خواندن فایل از ابر آروان (یا لوکال) و تبدیل بایت‌ها به رشته متنی
                    file_bytes = att.file.read()
                    file_string = file_bytes.decode('utf-8')

                    # چسباندن متن فایل با یک قالب‌بندی مشخص تا هوش مصنوعی گیج نشود
                    extracted_text += f"\n\n[محتوای فایل ضمیمه شده: {att.file_name}]\n{file_string}\n[پایان محتوای فایل]\n"
                except UnicodeDecodeError:
                    # اگر کاربر فایلی فرستاد که متن ساده (utf-8) نبود (مثل PDF یا Word بدون کتابخانه جانبی)
                    extracted_text += f"\n\n[خطا: محتوای فایل {att.file_name} قابل خواندن به عنوان متن ساده نیست.]\n"
                except Exception as e:
                    print(f"Error reading document {att.file_name}: {e}")

        # ۲. ترکیب متن تایپ شده خود کاربر + متنِ استخراج شده از فایل‌ها
        final_text = msg.content.strip() + extracted_text
        # ۳. بررسی اینکه آیا عکس هم وجود دارد یا خیر؟
        has_images = any(att.file_type == 'image' for att in attachments)

        # اگر پیام عکس داشت و مدل هم از عکس پشتیبانی می‌کرد
        if has_images and model.supports_vision:
            content_array = []

            # اول متن نهایی (پیام کاربر + محتوای فایل‌های txt) را اضافه می‌کنیم
            if final_text.strip():
                content_array.append({"type": "text", "text": final_text.strip()})

            # سپس تک‌تک عکس‌ها را به ساختار اضافه می‌کنیم
            for att in attachments:
                if att.file_type == 'image' and att.file:
                    if use_base64:
                        try:
                            # فایل دوباره به ابتدای خود برگردد (در صورتی که قبلا خوانده شده باشد)
                            att.file.seek(0)
                            file_content = att.file.read()
                            base64_encoded = base64.b64encode(file_content).decode('utf-8')
                            mime_type, _ = mimetypes.guess_type(att.file_name)
                            if not mime_type:
                                mime_type = 'image/jpeg'

                            content_array.append({
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{base64_encoded}"
                                }
                            })
                        except Exception as e:
                            print(f"Error encoding image {att.file_name}: {e}")
                    else:
                        content_array.append({
                            "type": "image_url",
                            "image_url": {
                                "url": att.file.url
                            }
                        })

            payload.append({'role': msg.role, 'content': content_array})
        else:
            # اگر پیامی فقط متن و فایل تکست بود (یا مدل ساپورت ویژن نداشت)
            payload.append({'role': msg.role, 'content': final_text.strip()})

    config = {
        'model_id': model.provider_model_id,
        'temperature': model.temperature,
        'max_tokens': model.max_output_tokens,
        'supports_reasoning': model.supports_reasoning,
        'reasoning_effort': model.reasoning_effort,
        'supports_search': model.supports_search,
    }
    return payload, config


@sync_to_async
def create_assistant_message(conversation, content):
    return Message.objects.create(
        conversation=conversation,
        role='assistant',
        content=content,
    )


async def generate_assistant_reply(conversation, use_reasoning=False, use_search=False):
    api_key = getattr(settings, 'OPENAI_API_KEY', '').strip()
    base_url = getattr(settings, 'OPENAI_BASE_URL', 'https://api.openai.com/v1')

    if not api_key:
        raise AIProviderConfigurationError('کلید API (OPENAI_API_KEY) در تنظیمات یافت نشد.')

    client = AsyncOpenAI(api_key=api_key, base_url=base_url)
    payload, config = await get_payload_and_config(conversation)

    kwargs = {
        'model': config['model_id'],
        'messages': payload,
        'temperature': config['temperature'],
        'max_tokens': config['max_tokens'],
    }

    if use_reasoning and config['supports_reasoning'] and config['reasoning_effort']:
        kwargs['reasoning_effort'] = config['reasoning_effort']

    if use_search and config['supports_search']:
        kwargs['tools'] = [{"type": "function", "function": {"name": "web_search", "description": "Search the web"}}]
        kwargs['tool_choice'] = "auto"

    try:
        response = await client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content

        if content is None:
            content = ""

        content = content.strip()
        if not content:
            raise AIProviderResponseError('مدل هوش مصنوعی پاسخ خالی برگرداند.')

        return await create_assistant_message(conversation, content)

    except Exception as exc:
        raise AIProviderResponseError(f'خطا در ارتباط با ارائه‌دهنده هوش مصنوعی: {exc}') from exc