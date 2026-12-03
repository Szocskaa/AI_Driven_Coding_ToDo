from django.db import models
from django.utils import timezone


class Entry(models.Model):
    """One note or todo. S7 adds the owner."""

    class Kind(models.TextChoices):
        TODO = "todo", "Todo"
        NOTE = "note", "Note"

    kind = models.CharField(max_length=4, choices=Kind.choices, default=Kind.TODO)
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    done = models.BooleanField(default=False)  # only meaningful for todos
    due_at = models.DateTimeField(null=True, blank=True)  # todos only
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]  # newest first
        verbose_name_plural = "entries"

    def __str__(self):
        return self.title

    @property
    def is_todo(self):
        return self.kind == self.Kind.TODO

    @property
    def is_overdue(self):
        """An open todo whose due date has passed."""
        return (
            self.is_todo
            and not self.done
            and self.due_at is not None
            and self.due_at < timezone.now()
        )
