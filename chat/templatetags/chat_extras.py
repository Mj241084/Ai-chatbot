from django import template
from chat.utils import render_message_content

register = template.Library()


@register.filter(name='render_message_html')
def render_message_html(message):
    return render_message_content(getattr(message, 'content', ''), getattr(message, 'role', 'user'))
