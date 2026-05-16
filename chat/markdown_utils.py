from copy import deepcopy

import markdown as md
import nh3

ALLOWED_TAGS = set(nh3.ALLOWED_TAGS) | {
    'p', 'pre', 'code', 'hr', 'br', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td', 'del', 'sup', 'sub'
}

ALLOWED_ATTRIBUTES = deepcopy(nh3.ALLOWED_ATTRIBUTES)
ALLOWED_ATTRIBUTES.update({
    'a': {'href', 'title', 'target'},
    'th': {'align'},
    'td': {'align'},
    'code': set(),
    'pre': set(),
    'table': set(),
})

MARKDOWN_EXTENSIONS = [
    'extra',
    'nl2br',
    'sane_lists',
]


def render_markdown(text: str) -> str:
    source = (text or '').strip()
    if not source:
        return ''

    html = md.markdown(
        source,
        extensions=MARKDOWN_EXTENSIONS,
        output_format='html5',
    )
    return nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        link_rel='noopener noreferrer nofollow',
    )
