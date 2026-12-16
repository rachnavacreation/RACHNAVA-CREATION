"""
RACHNAVA CREATION — Models
"""

from django.db import models


class SiteStats(models.Model):
    """Homepage hero stats, edited via Django admin (singleton row)."""

    projects_delivered = models.PositiveIntegerField(default=0)
    industries_served = models.PositiveIntegerField(default=0)
    client_retention = models.PositiveIntegerField(default=0)
    post_launch_support_days = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site Stats"
        verbose_name_plural = "Site Stats"

    def __str__(self):
        return "Site Stats"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Return the singleton stats row, creating it with zeros if needed."""
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
