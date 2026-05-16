from django.db import migrations


def seed_models(apps, schema_editor):
    AIModel = apps.get_model('chat', 'AIModel')
    defaults = [
        {
            'name': 'Llama 3.1 8B',
            'slug': 'llama3-1-8b',
            'provider_model_id': 'llama3.1-8b',
            'description': 'مدل سریع برای گفتگوهای عمومی و پاسخ‌های سبک.',
            'temperature': 0.7,
            'max_completion_tokens': 2048,
            'reasoning_effort': '',
            'is_active': True,
            'sort_order': 1,
        },
        {
            'name': 'GPT OSS 120B',
            'slug': 'gpt-oss-120b',
            'provider_model_id': 'gpt-oss-120b',
            'description': 'مدل قدرتمند برای پاسخ‌های عمیق‌تر، کدنویسی و reasoning.',
            'temperature': 0.7,
            'max_completion_tokens': 4096,
            'reasoning_effort': 'medium',
            'is_active': True,
            'sort_order': 2,
        },
        {
            'name': 'Qwen 3 235B Instruct',
            'slug': 'qwen-3-235b-a22b-instruct-2507',
            'provider_model_id': 'qwen-3-235b-a22b-instruct-2507',
            'description': 'مدل preview مناسب برای پاسخ‌های طولانی و عمومی.',
            'temperature': 0.7,
            'max_completion_tokens': 4096,
            'reasoning_effort': '',
            'is_active': True,
            'sort_order': 3,
        },
        {
            'name': 'Z.ai GLM 4.7',
            'slug': 'zai-glm-4-7',
            'provider_model_id': 'zai-glm-4.7',
            'description': 'مدل preview با reasoning و توانایی خوب در مسائل پیچیده‌تر.',
            'temperature': 0.7,
            'max_completion_tokens': 4096,
            'reasoning_effort': '',
            'is_active': True,
            'sort_order': 4,
        },
    ]

    for item in defaults:
        AIModel.objects.update_or_create(
            provider_model_id=item['provider_model_id'],
            defaults=item,
        )


def unseed_models(apps, schema_editor):
    AIModel = apps.get_model('chat', 'AIModel')
    AIModel.objects.filter(provider_model_id__in=[
        'llama3.1-8b',
        'gpt-oss-120b',
        'qwen-3-235b-a22b-instruct-2507',
        'zai-glm-4.7',
    ]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('chat', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_models, unseed_models),
    ]
