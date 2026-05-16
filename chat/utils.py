from django.utils.html import escape
from django.utils.safestring import mark_safe
import bleach
import markdown

_ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS).union({
    'p', 'pre', 'code', 'blockquote', 'hr', 'br',
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'table', 'thead', 'tbody', 'tr', 'th', 'td',
    'ul', 'ol', 'li', 'span',
})
_ALLOWED_ATTRIBUTES = {
    '*': ['class'],
    'a': ['href', 'title', 'target', 'rel'],
    'code': ['class'],
    'span': ['class'],
}


def render_message_content(content: str, role: str) -> str:
    text = (content or '').strip()
    if not text:
        return ''

    if role != 'assistant':
        return mark_safe(escape(text).replace('\n', '<br>'))

    rendered = markdown.markdown(
        text,
        extensions=['fenced_code', 'tables', 'sane_lists', 'nl2br'],
        output_format='html5',
    )
    cleaned = bleach.clean(
        rendered,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        protocols=bleach.sanitizer.ALLOWED_PROTOCOLS,
        strip=True,
    )
    linked = bleach.linkify(cleaned)
    return mark_safe(linked)
