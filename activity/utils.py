from activity.models import Activity, RecentView


def log_activity(action, entity_type, entity_id, description):
    Activity.objects.create(
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description[:400],
    )


def record_view(entity_type, entity_id, title, url):
    RecentView.objects.update_or_create(
        entity_type=entity_type,
        entity_id=entity_id,
        defaults={"title": title[:255], "url": url[:500]},
    )
    extras = RecentView.objects.order_by("-viewed_at")[40:]
    if extras:
        RecentView.objects.filter(pk__in=[row.pk for row in extras]).delete()
