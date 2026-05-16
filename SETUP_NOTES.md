# Update Documentation

## مستندات استقرار

- [ArvanCloud Deployment](DEPLOYMENT_LIARA.md) - راهنمای استقرار روی ArvanCloud

## مستندات توسعه

برای کمک‌های توسعه مراجعه کنید:
- [Contributing Guide](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## نکات مهم

### Supported AI Models
- **OpenAI**: GPT-4, GPT-3.5-turbo و غیره
- **Claude**: Claude 3 Opus, Sonnet, Haiku

### Storage
- **Default**: Local filesystem
- **Production**: ArvanCloud S3

### Required Environment Variables

```bash
# Essential
SECRET_KEY              # Django secret key
OPENAI_API_KEY         # OpenAI API key
CLAUDE_API_KEY         # Claude API key

# Optional (ArvanCloud)
USE_ARVANCLOUD         # True/False
ARVAN_ACCESS_KEY_ID    # ArvanCloud access key
ARVAN_SECRET_ACCESS_KEY # ArvanCloud secret key
ARVAN_BUCKET_NAME      # Bucket name
ARVAN_ENDPOINT_URL     # S3 endpoint (optional)
```

## Docker

```bash
# Build and run
docker-compose up --build

# View logs
docker-compose logs -f web

# Run migrations in container
docker-compose exec web python manage.py migrate

# Create superuser in container
docker-compose exec web python manage.py createsuperuser
```

## اختلاف‌های اصلی این نسخه

✅ **حذف شده**:
- Cerebras SDK
- Liara deployment config

✨ **اضافه شده**:
- OpenAI support
- Claude (Anthropic) support
- ArvanCloud S3 integration
- Docker support
- GitHub Actions CI/CD

