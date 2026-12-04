from django.conf import settings
from django.db import models
from django.utils import dateformat, timezone


class Entry(models.Model):
    """One note or todo. It belongs to one user."""

    class Kind(models.TextChoices):
        TODO = "todo", "Todo"
        NOTE = "note", "Note"

    # Empty only for entries made before accounts existed; see views.signup.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,  # deleting a user deletes their entries
        related_name="entries",  # user.entries = all entries of that user
        null=True,
    )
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

    @property
    def due_label(self):
        """Short text for the list, e.g. "DUE 5 DEC · 16:00" (with the year if it isn't this year)."""
        due = timezone.localtime(self.due_at)
        day = "j M" if due.year == timezone.localtime().year else "j M Y"
        word = "OVERDUE" if self.is_overdue else "DUE"
        return f"{word} {dateformat.format(due, day + ' · H:i')}".upper()
