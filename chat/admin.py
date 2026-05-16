from django.contrib import admin
from .models import AIModel, Conversation, Message


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'provider_model_id', 'is_active', 'sort_order', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'provider_model_id', 'description')
    prepopulated_fields = {'slug': ('provider_model_id',)}
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('name', 'slug', 'provider_model_id', 'description', 'is_active', 'sort_order')
        }),
        ('تنظیمات تولید پاسخ', {
            'fields': ('system_prompt', 'temperature', 'max_output_tokens', 'reasoning_effort','supports_search','supports_vision','supports_documents')
        }),
    )


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('role', 'content', 'edited_at', 'created_at', 'updated_at')
    can_delete = False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'model', 'updated_at')
    list_filter = ('model', 'created_at')
    search_fields = ('title', 'user__username')
    inlines = [MessageInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('short_content', 'role', 'conversation', 'created_at', 'edited_at')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'conversation__title', 'conversation__user__username')

    def short_content(self, obj):
        return obj.content[:80]
    short_content.short_description = 'متن پیام'
