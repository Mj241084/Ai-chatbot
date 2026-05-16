from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path('api/send/', views.send_message, name='send_message'),

    # === مسیرهای جدید برای مدیریت فایل‌ها (Attachments) ===
    path('api/attachment/upload/', views.upload_attachment, name='upload_attachment'),
    path('api/attachment/<uuid:attachment_id>/delete/', views.delete_attachment, name='delete_attachment'),

    path('api/conversation/<uuid:conversation_id>/rename/', views.rename_conversation, name='rename_conversation'),
    path('api/conversation/<uuid:conversation_id>/delete/', views.delete_conversation, name='delete_conversation'),
    path('api/conversation/<uuid:conversation_id>/model/', views.change_conversation_model,
         name='change_conversation_model'),
    path('api/conversation/<uuid:conversation_id>/messages/', views.conversation_messages,
         name='conversation_messages'),
    path('api/message/<int:message_id>/edit/', views.edit_message, name='edit_message'),
    path('api/message/<int:message_id>/delete/', views.delete_message, name='delete_message'),
    path('api/report/', views.report_issue, name='report_issue'),
]