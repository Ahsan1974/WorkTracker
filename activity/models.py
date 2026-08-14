from django.db import models


class Activity(models.Model):
    action = models.CharField(max_length=50, db_index=True)
    entity_type = models.CharField(max_length=50, db_index=True)
    entity_id = models.PositiveIntegerField()
    description = models.CharField(max_length=400)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-timestamp"]
        verbose_name_plural = "Activities"
        indexes = [
            models.Index(fields=["entity_type", "entity_id"]),
        ]

    def __str__(self):
        return f"{self.timestamp:%Y-%m-%d %H:%M} {self.description}"


class RecentView(models.Model):
    entity_type = models.CharField(max_length=50)
    entity_id = models.PositiveIntegerField()
    title = models.CharField(max_length=255)
    url = models.CharField(max_length=500)
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-viewed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["entity_type", "entity_id"],
                name="uniq_recent_view_entity",
            )
        ]

    def __str__(self):
        return self.title
