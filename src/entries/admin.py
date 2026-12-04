from django.contrib import admin

from .models import Entry


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "done", "done_at", "created_at", "deleted_at"]
    list_filter = ["done"]
    search_fields = ["title"]
