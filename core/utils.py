from django.utils.text import slugify

from core.models import Tag


def parse_and_set_tags(instance, tag_string):
    names = []
    seen = set()
    for raw in (tag_string or "").split(","):
        name = raw.strip()
        key = name.lower()
        if name and key not in seen:
            seen.add(key)
            names.append(name)
    tags = []
    for name in names:
        slug = slugify(name)[:80] or "tag"
        tag, created = Tag.objects.get_or_create(slug=slug, defaults={"name": name})
        if not created and tag.name != name and name.lower() == tag.name.lower():
            pass
        tags.append(tag)
    instance.tags.set(tags)
    return tags


def tags_to_string(instance):
    if not instance.pk:
        return ""
    return ", ".join(tag.name for tag in instance.tags.all())
