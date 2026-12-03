from django.db import models


class Entry(models.Model):
    """One note or todo. S6 adds kind and due date, S7 adds the owner."""

    title = models.CharField(max_length=200)
    done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]  # newest first
        verbose_name_plural = "entries"

    def __str__(self):
        return self.title
