"""
RACHNAVA CREATION — Admin
"""

from django.contrib import admin

from .models import SiteStats


@admin.register(SiteStats)
class SiteStatsAdmin(admin.ModelAdmin):
    fieldsets = (
        (None, {
            'fields': (
                'projects_delivered',
                'industries_served',
                'client_retention',
                'post_launch_support_days',
            ),
        }),
    )
    readonly_fields = ('updated_at',)

    def has_add_permission(self, request):
        return not SiteStats.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
