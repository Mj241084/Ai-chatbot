# Deployment on ArvanCloud

## تنظیم ArvanCloud

1. **فایل `arvan.json`** - تنظیمات ArvanCloud (اختیاری)
2. **متغیرهای محیطی** - تنظیم از داشبورد ArvanCloud

## متغیرهای محیطی مورد نیاز

```
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.arvan.run,www.your-domain.arvan.run
OPENAI_API_KEY=your-openai-key
CLAUDE_API_KEY=your-claude-key
DATABASE_URL=postgresql://...
USE_ARVANCLOUD=True
ARVAN_ACCESS_KEY_ID=your-arvan-access-key
ARVAN_SECRET_ACCESS_KEY=your-arvan-secret-key
ARVAN_BUCKET_NAME=your-bucket
ARVAN_ENDPOINT_URL=https://s3.ir-thr-at1.arvanstorage.com
```

## دستورات استقرار

```bash
# روی داشبورد ArvanCloud app بسازید
# فایل‌های خود را push کنید
git push
```

## بیشتر اطلاعات

- [مستندات ArvanCloud](https://www.arvancloud.ir/)
- [Django on ArvanCloud](https://arvancloud.ir/en/product/app-platform)
