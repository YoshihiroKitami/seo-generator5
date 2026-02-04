import json

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def escapejs_json(value):
    """
    値をJavaScriptで安全に使用できるJSON文字列に変換する
    """
    if value is None or value == "":
        return mark_safe('""')
    return mark_safe(json.dumps(value, ensure_ascii=False))
