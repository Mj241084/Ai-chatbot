import os
import json
from asgiref.sync import sync_to_async
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from .models import AIModel, Conversation, Message, Report, Attachment
from .services import generate_assistant_reply, AIProviderConfigurationError, AIProviderResponseError
from .utils import render_message_content

# محدودیت حجم فایل (مثلا 20 مگابایت)
MAX_FILE_SIZE = 20 * 1024 * 1024


# --- Database Helper Functions (Sync to Async) ---

def _conversation_to_dict(conversation):
    return {
        'id': str(conversation.id),
        'title': conversation.title,
        'model_name': conversation.model.name,
        'model_id': str(conversation.model.id),
        'updated_at': timezone.localtime(conversation.updated_at).strftime('%Y-%m-%d %H:%M'),
    }


def _message_to_dict(message):
    # دریافت اتچمنت‌ها برای نمایش در تاریخچه
    attachments = []
    for att in message.attachments.all():
        attachments.append({
            'id': str(att.id),
            'name': att.file_name,
            'url': att.file.url if att.file else '',
            'type': att.file_type,
            'size': att.file_size
        })

    return {
        'id': message.id,
        'role': message.role,
        'content': message.content,
        'edited': bool(message.edited_at),
        'created_at': timezone.localtime(message.created_at).strftime('%Y-%m-%d %H:%M'),
        'rendered_content': str(render_message_content(message.content, message.role)),
        'attachments': attachments  # اضافه شدن اتچمنت‌ها به خروجی
    }


def _get_owned_conversation(user, conversation_id):
    return get_object_or_404(
        Conversation.objects.select_related('model', 'user').prefetch_related('messages', 'messages__attachments'),
        pk=conversation_id,
        user=user,
    )


@sync_to_async
def fetch_chat_home_data(user, conversation_id_param):
    conversations = list(
        user.conversations.select_related('model').prefetch_related('messages', 'messages__attachments').all())
    current_conversation = None
    if conversation_id_param:
        current_conversation = get_object_or_404(
            user.conversations.select_related('model').prefetch_related('messages', 'messages__attachments'),
            pk=conversation_id_param,
        )
    elif conversations:
        current_conversation = conversations[0]

    models = list(AIModel.objects.filter(is_active=True))

    models_config = {
        str(m.id): {
            'supports_reasoning': m.supports_reasoning,
            'supports_search': m.supports_search,
            'supports_vision': m.supports_vision,
            'supports_documents': m.supports_documents
        } for m in models
    }

    return conversations, current_conversation, models, models_config


@sync_to_async
def process_send_message_db(user, conversation_id, model_id, content, attachment_ids=None):
    if conversation_id:
        conversation = _get_owned_conversation(user, conversation_id)
    else:
        model = get_object_or_404(AIModel, pk=model_id, is_active=True)
        conversation = Conversation.objects.create(user=user, model=model)

    user_message = Message.objects.create(conversation=conversation, role='user', content=content)

    # اتصال فایل‌های آپلود شده (Orphan) به این پیام
    if attachment_ids:
        attachments = Attachment.objects.filter(id__in=attachment_ids, user=user, message__isnull=True)
        attachments.update(message=user_message)

    if conversation.messages.filter(role='user').count() == 1 and conversation.title == 'گفت‌وگوی جدید':
        conversation.auto_set_title_from_text(content if content else "ارسال فایل")

    # رفرش پیام برای گرفتن اتچمنت‌های متصل شده
    user_message.refresh_from_db()
    return conversation, user_message


@sync_to_async
def cleanup_failed_message(user_message_id, conversation_id):
    try:
        msg = Message.objects.get(id=user_message_id)
        conv = msg.conversation
        msg.delete()
        if not conv.messages.exists():
            conv.delete()
    except Exception:
        pass


@sync_to_async
def refresh_and_serialize_conversation(conversation, user_message, assistant_message):
    conversation.refresh_from_db()
    return {
        'conversation': _conversation_to_dict(conversation),
        'user_message': _message_to_dict(user_message) if user_message else None,
        'assistant_message': _message_to_dict(assistant_message) if assistant_message else None,
        'messages': [_message_to_dict(m) for m in conversation.messages.all()]
    }


# بقیه توابع دیتابیسی (rename, delete_conv, و...) بدون تغییر باقی می‌مانند
@sync_to_async
def process_rename_db(user, conversation_id, title):
    conversation = _get_owned_conversation(user, conversation_id)
    conversation.title = title[:255]
    conversation.save(update_fields=['title', 'updated_at'])
    return _conversation_to_dict(conversation)


@sync_to_async
def process_delete_conv_db(user, conversation_id):
    conversation = _get_owned_conversation(user, conversation_id)
    conversation.delete()


@sync_to_async
def process_change_model_db(user, conversation_id, model_id):
    conversation = _get_owned_conversation(user, conversation_id)
    model = get_object_or_404(AIModel, pk=model_id, is_active=True)
    conversation.model = model
    conversation.save(update_fields=['model', 'updated_at'])
    return _conversation_to_dict(conversation)


@sync_to_async
def process_edit_message_db(user, message_id, content):
    message = get_object_or_404(
        Message.objects.select_related('conversation', 'conversation__model', 'conversation__user'),
        pk=message_id,
        conversation__user=user,
    )
    if message.role != 'user':
        raise ValueError('فعلاً فقط ویرایش پیام‌های کاربر پشتیبانی می‌شود.')

    conversation = message.conversation
    subsequent_messages = conversation.messages.filter(created_at__gt=message.created_at)
    subsequent_messages.delete()

    message.content = content
    message.edited_at = timezone.now()
    message.save(update_fields=['content', 'edited_at', 'updated_at'])

    if conversation.messages.filter(role='user').count() == 1:
        conversation.auto_set_title_from_text(content)

    return conversation


@sync_to_async
def process_delete_message_db(user, message_id):
    message = get_object_or_404(Message.objects.select_related('conversation'), pk=message_id, conversation__user=user)
    conversation = message.conversation
    if message.role == 'user':
        conversation.messages.filter(created_at__gte=message.created_at).delete()
    else:
        message.delete()
    if not conversation.messages.exists():
        conversation.title = 'گفت‌وگوی جدید'
        conversation.save(update_fields=['title', 'updated_at'])
    conversation.refresh_from_db()
    return str(conversation.id), _conversation_to_dict(conversation), [_message_to_dict(m) for m in
                                                                       conversation.messages.all()]


@sync_to_async
def get_conversation_messages_db(user, conversation_id):
    conversation = _get_owned_conversation(user, conversation_id)
    return _conversation_to_dict(conversation), [_message_to_dict(m) for m in conversation.messages.all()]


@sync_to_async
def create_report_db(user, conversation_id, description):
    conversation = None
    if conversation_id:
        try:
            conversation = _get_owned_conversation(user, conversation_id)
        except Exception:
            pass
    Report.objects.create(user=user, conversation=conversation, description=description)


# --- عملیات مربوط به آپلود فایل (Sync to Async) ---

@sync_to_async
def save_attachment_db(user, uploaded_file):
    # گرفتن پسوند فایل (بدون نقطه)
    ext = os.path.splitext(uploaded_file.name)[1].lower().lstrip('.')

    image_exts = getattr(settings, 'SUPPORTED_IMAGE_EXTENSIONS', [])
    doc_exts = getattr(settings, 'SUPPORTED_DOCUMENT_EXTENSIONS', [])

    # اعتبارسنجی فرمت فایل
    if ext in image_exts:
        file_type = Attachment.FileType.IMAGE
    elif ext in doc_exts:
        file_type = Attachment.FileType.DOCUMENT
    else:
        # اگر فرمت مجاز نبود، ارور پرتاب می‌کنیم تا فایل روی آروان ذخیره نشود
        raise ValueError(f"فرمت فایل (.{ext}) پشتیبانی نمی‌شود.")

    attachment = Attachment.objects.create(
        user=user,
        message=None,
        file=uploaded_file,
        file_name=uploaded_file.name[:255],
        file_size=uploaded_file.size,
        file_type=file_type
    )
    return {
        'id': str(attachment.id),
        'name': attachment.file_name,
        'url': attachment.file.url,
        'type': attachment.file_type,
        'size': attachment.file_size
    }


@sync_to_async
def remove_attachment_db(user, attachment_id):
    attachment = get_object_or_404(Attachment, id=attachment_id, user=user)
    # پاک کردن فیزیکی فایل از Storage (S3 یا لوکال)
    if attachment.file:
        attachment.file.delete(save=False)
    attachment.delete()


# --- ASYNC VIEWS ---
@login_required
async def upload_attachment(request):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'متد نامعتبر'}, status=405)

    uploaded_file = request.FILES.get('file')
    if not uploaded_file:
        return JsonResponse({'ok': False, 'error': 'فایلی ارسال نشده است.'}, status=400)

    if uploaded_file.size > MAX_FILE_SIZE:
        return JsonResponse({'ok': False, 'error': f'حجم فایل نباید بیشتر از {MAX_FILE_SIZE // (1024*1024)} مگابایت باشد.'}, status=400)

    try:
        attachment_data = await save_attachment_db(request.user, uploaded_file)
        return JsonResponse({'ok': True, 'attachment': attachment_data})
    except ValueError as e:
        # ارور مربوط به فرمت غیرمجاز
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'ok': False, 'error': "خطا در آپلود فایل."}, status=500)


@login_required
async def delete_attachment(request, attachment_id):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'متد نامعتبر'}, status=405)
    try:
        await remove_attachment_db(request.user, attachment_id)
        return JsonResponse({'ok': True})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': 'خطا در حذف فایل.'}, status=400)


@login_required
async def chat_home(request):
    if request.method != 'GET':
        raise Http404()

    conversation_id = request.GET.get('conversation')
    conversations, current_conversation, models, models_config = await fetch_chat_home_data(request.user,
                                                                                            conversation_id)

    return render(request, 'chat/chat.html', {
        'conversations': conversations,
        'current_conversation': current_conversation,
        'models': models,
        'models_config_json': json.dumps(models_config)
    })


@login_required
async def send_message(request):
    if request.method != 'POST':
        raise Http404()

    data = json.loads(request.body or '{}')
    content = (data.get('content') or '').strip()
    conversation_id = data.get('conversation_id')
    model_id = data.get('model_id')
    attachment_ids = data.get('attachment_ids', [])  # دریافت لیست فایل‌ها

    use_reasoning = data.get('use_reasoning', False)
    use_search = data.get('use_search', False)

    if not content and not attachment_ids:
        return JsonResponse({'ok': False, 'error': 'پیام نمی‌تواند کاملاً خالی باشد.'}, status=400)

    # بررسی پشتیبانی مدل از فایل‌ها (امنیت بک‌اند)
    model_obj = await sync_to_async(get_object_or_404)(AIModel, pk=model_id)
    if attachment_ids and not model_obj.supports_vision and not model_obj.supports_documents:
        return JsonResponse({'ok': False, 'error': 'این مدل از پردازش فایل پشتیبانی نمی‌کند.'}, status=400)

    conversation, user_message = await process_send_message_db(request.user, conversation_id, model_id, content,
                                                               attachment_ids)

    try:
        assistant_message = await generate_assistant_reply(
            conversation,
            use_reasoning=use_reasoning,
            use_search=use_search
        )
    except (AIProviderConfigurationError, AIProviderResponseError) as exc:
        await cleanup_failed_message(user_message.id, conversation.id)
        return JsonResponse({'ok': False, 'error': str(exc)}, status=400)

    resp_data = await refresh_and_serialize_conversation(conversation, user_message, assistant_message)
    resp_data['ok'] = True
    return JsonResponse(resp_data)


# بقیه ویوها بدون تغییر باقی می‌مانند (rename_conversation, delete_conversation و ...)
@login_required
async def rename_conversation(request, conversation_id):
    if request.method != 'POST': raise Http404()
    data = json.loads(request.body or '{}')
    title = (data.get('title') or '').strip()
    if not title: return JsonResponse({'ok': False, 'error': 'عنوان خالی است.'}, status=400)
    conv_dict = await process_rename_db(request.user, conversation_id, title)
    return JsonResponse({'ok': True, 'conversation': conv_dict})


@login_required
async def delete_conversation(request, conversation_id):
    if request.method != 'POST': raise Http404()
    await process_delete_conv_db(request.user, conversation_id)
    return JsonResponse({'ok': True, 'conversation_id': str(conversation_id)})


@login_required
async def change_conversation_model(request, conversation_id):
    if request.method != 'POST': raise Http404()
    data = json.loads(request.body or '{}')
    conv_dict = await process_change_model_db(request.user, conversation_id, data.get('model_id'))
    return JsonResponse({'ok': True, 'conversation': conv_dict})


@login_required
async def edit_message(request, message_id):
    if request.method != 'POST': raise Http404()
    data = json.loads(request.body or '{}')
    content = (data.get('content') or '').strip()
    use_reasoning = data.get('use_reasoning', False)
    use_search = data.get('use_search', False)
    if not content: return JsonResponse({'ok': False, 'error': 'متن پیام خالی است.'}, status=400)
    try:
        conversation = await process_edit_message_db(request.user, message_id, content)
    except ValueError as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    try:
        assistant_message = await generate_assistant_reply(conversation, use_reasoning=use_reasoning,
                                                           use_search=use_search)
    except Exception as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=400)
    resp_data = await refresh_and_serialize_conversation(conversation, None, assistant_message)
    resp_data['ok'] = True
    return JsonResponse(resp_data)


@login_required
async def delete_message(request, message_id):
    if request.method != 'POST': raise Http404()
    conv_id, conv_dict, messages = await process_delete_message_db(request.user, message_id)
    return JsonResponse({'ok': True, 'conversation_id': conv_id, 'conversation': conv_dict, 'messages': messages})


@login_required
async def conversation_messages(request, conversation_id):
    if request.method != 'GET': raise Http404()
    conv_dict, messages = await get_conversation_messages_db(request.user, conversation_id)
    return JsonResponse({'ok': True, 'conversation': conv_dict, 'messages': messages})


@login_required
async def report_issue(request):
    if request.method != 'POST': raise Http404()
    data = json.loads(request.body or '{}')
    desc = (data.get('description') or '').strip()
    if not desc: return JsonResponse({'ok': False, 'error': 'توضیحات خالی است.'}, status=400)
    await create_report_db(request.user, data.get('conversation_id'), desc)
    return JsonResponse({'ok': True, 'message': 'گزارش ثبت شد.'})