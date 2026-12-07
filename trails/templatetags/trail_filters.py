from django import template

register = template.Library()


@register.filter
def difficulty_label(value):
    labels = {
        "easy": "Easy",
        "moderate": "Moderate",
        "hard": "Hard",
    }
    return labels.get(value, value)

@register.simple_tag
def trail_count_label(count):
    if count == 1:
        return "1 hiking trail"
    return f"{count} hiking trails"
