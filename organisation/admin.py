from django.contrib import admin
from .models import TeamType, AuditLog


@admin.register(TeamType)
class TeamTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'action', 'target_model', 'target_name')
    list_filter = ('action', 'target_model')
    readonly_fields = ('timestamp',)
