import re

from django import template
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe


register = template.Library()
TECH_KEYWORDS = (
    "Python", "JavaScript", "HTML", "CSS", "React", "Django", "MongoDB", "MySQL", "AWS",
)
TECH_PATTERN = re.compile(r"\b(" + "|".join(re.escape(word) for word in TECH_KEYWORDS) + r")\b")


@register.filter

def highlight_tech(value):
    escaped = conditional_escape(value or "")
    highlighted = TECH_PATTERN.sub(r'<mark class="kw">\1</mark>', str(escaped))
    return mark_safe(highlighted)
