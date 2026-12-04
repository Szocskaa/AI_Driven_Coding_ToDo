from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import dateformat, timezone


class EntryQuerySet(models.QuerySet):
    """Shortcuts for lists of entries, e.g. user.entries.active()."""

    def active(self):
        return self.filter(deleted_at=None)

    def in_trash(self):
        return self.exclude(deleted_at=None).order_by("-deleted_at")  # last deleted first

    def expired(self, days):
        """Entries that were in the trash for this many days or longer."""
        return self.filter(deleted_at__lte=timezone.now() - timedelta(days=days))

    def archived(self, days):
        """Todos that were done this many days ago or earlier. 0 days = never archive."""
        if days == 0:
            return self.none()
        limit = timezone.now() - timedelta(days=days)
        return self.active().filter(kind=Entry.Kind.TODO, done_at__lte=limit).order_by("-done_at")

    def current_todos(self, days):
        """The todos for todos.exe: all that are not in the trash or the archive."""
        todos = self.active().filter(kind=Entry.Kind.TODO)
        if days == 0:
            return todos
        return todos.exclude(done_at__lte=timezone.now() - timedelta(days=days))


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
    done_at = models.DateTimeField(null=True, blank=True)  # set by save()
    due_at = models.DateTimeField(null=True, blank=True)  # todos only
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)  # empty = not in the trash

    objects = EntryQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]  # newest first
        verbose_name_plural = "entries"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """Remember when a todo was marked as done; forget it when it is open again."""
        if not self.done:
            self.done_at = None
        elif self.done_at is None:
            self.done_at = timezone.now()
        super().save(*args, **kwargs)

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


class UserSettings(models.Model):
    """The choices of one user in settings.exe."""

    class Background(models.TextChoices):
        DAY = "day", "Day (lilac)"
        NIGHT = "night", "Night (stars)"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="settings"
    )
    archive_days = models.PositiveSmallIntegerField(
        choices=[(3, "3 days"), (7, "7 days"), (0, "never")], default=3
    )
    trash_days = models.PositiveSmallIntegerField(
        choices=[(30, "30 days"), (7, "7 days")], default=30
    )
    background = models.CharField(
        max_length=5, choices=Background.choices, default=Background.DAY
    )

    class Meta:
        verbose_name_plural = "user settings"

    def __str__(self):
        return f"Settings of {self.user}"
