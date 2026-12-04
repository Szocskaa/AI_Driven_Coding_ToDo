from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import dateformat, timezone
from django.views.decorators.http import require_POST

from ai import llm, speech

from .forms import BrainDumpFormSet, NoteForm, ProposalForm, SettingsForm, TodoForm
from .models import Entry, UserSettings

PROGRESS_BLOCKS = 20  # number of blocks in a full (100%) progress bar


@login_not_required
def signup(request):
    """Create an account and log the new user in."""
    if request.user.is_authenticated:
        return redirect("entries:home")

    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        # Entries from before accounts existed go to the first person who signs up.
        Entry.objects.filter(owner=None).update(owner=user)
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("entries:home")

    return render(request, "entries/signup.html", {"form": form})


def get_status(request):
    """Read the chosen filter from the URL, e.g. /?status=open. Default: all."""
    status = request.GET.get("status")
    return status if status in ("open", "done") else "all"


def get_home_url(request):
    """The address of the start page with the chosen filter."""
    return f"{reverse('entries:home')}?status={get_status(request)}"


def redirect_home(request):
    """Go back to the start page and keep the chosen filter."""
    return redirect(get_home_url(request))


def get_settings(user):
    """The user's saved settings, or the default ones if nothing was saved yet."""
    return UserSettings.objects.filter(user=user).first() or UserSettings(user=user)


def get_days_left(since, days):
    """How many of these days are left, counted from the date `since`."""
    return days - (timezone.now() - since).days


def get_progress(todos):
    """Count the todos and work out how full the progress bar is."""
    total = todos.count()
    done = todos.filter(done=True).count()

    if total == 0:  # avoid dividing by zero
        percent = 0
        blocks = 0
    else:
        # // rounds down, so the bar is only full when every todo is done.
        percent = done * 100 // total
        blocks = done * PROGRESS_BLOCKS // total

    return {
        "done": done,
        "total": total,
        "percent": percent,
        "blocks": range(blocks),  # the template draws one block per item
    }


def render_home(
    request,
    todo_form=None,
    note_form=None,
    proposal=None,
    dump=None,
    proposal_text="",
    assistant_text="",
):
    """Draw the start page. Forms with errors or an AI proposal can be passed in."""
    # Both forms are on the same page; auto_id keeps their HTML ids different.
    todo_form = todo_form or TodoForm(auto_id="todo_%s")
    note_form = note_form or NoteForm(auto_id="note_%s")

    archive_days = get_settings(request.user).archive_days
    todos = request.user.entries.current_todos(archive_days)
    progress = get_progress(todos)  # counts all of them, whatever the filter

    status = get_status(request)
    if status != "all":
        todos = todos.filter(done=(status == "done"))
    for todo in todos:
        if todo.done and archive_days:  # 0 = never
            todo.days_left = get_days_left(todo.done_at, archive_days)

    return render(
        request,
        "entries/home.html",
        {
            "todo_form": todo_form,
            "note_form": note_form,
            "todos": todos,
            "status": status,
            "notes": request.user.entries.active().filter(kind=Entry.Kind.NOTE),
            "progress": progress,
            "ai_available": llm.is_available(),
            "voice_available": speech.is_available(),
            "proposal": proposal,
            "dump": dump,
            "proposal_text": proposal_text,
            "assistant_text": assistant_text,
        },
    )


def home(request):
    """Start page: one window for the todos and one for the notes (newest first)."""
    request.user.entries.expired(get_settings(request.user).trash_days).delete()

    if request.method == "POST":
        # The notes form sends a hidden field kind=note. Anything else is a todo.
        if request.POST.get("kind") == Entry.Kind.NOTE:
            form = NoteForm(request.POST, auto_id="note_%s")
            forms = {"note_form": form}
        else:
            form = TodoForm(request.POST, auto_id="todo_%s")
            forms = {"todo_form": form}

        if form.is_valid():
            form.instance.owner = request.user
            form.save()
            messages.success(request, "Entry added.")
            return redirect_home(request)  # redirect so a reload doesn't add it twice
        return render_home(request, **forms)

    return render_home(request)


@require_POST
def smart_add(request):
    """A1/A3: the AI turns free text into one proposal, or a list (brain dump).

    Nothing is saved yet: the user checks the proposal(s) first.
    """
    text = request.POST.get("title", "").strip()
    if not text:
        messages.error(request, "Type something first, then press Smart add.")
        return redirect_home(request)

    try:
        suggestions = llm.parse_entries(text, timezone.localtime().replace(tzinfo=None))
    except llm.AIError as error:
        messages.error(request, str(error))
        # Keep what the user typed so nothing is lost.
        return render_home(request, assistant_text=text)

    initial = [
        {"kind": s.kind, "title": s.title, "due_at": s.due_at, "body": s.body}
        for s in suggestions
    ]
    if len(initial) == 1:  # A1: one entry, one card
        proposal = ProposalForm(initial=initial[0], auto_id="ai_%s")
        return render_home(request, proposal=proposal, proposal_text=text)

    dump = BrainDumpFormSet(initial=initial, prefix="dump")  # A3: a list to tick
    return render_home(request, dump=dump, proposal_text=text)


@require_POST
def save_proposal(request):
    """A1: save the AI proposal after the user checked (and maybe changed) it."""
    proposal = ProposalForm(request.POST, auto_id="ai_%s")
    if proposal.is_valid():
        proposal.instance.owner = request.user
        proposal.save()
        messages.success(request, "Entry added.")
        return redirect_home(request)
    return render_home(
        request, proposal=proposal, proposal_text=request.POST.get("original", "")
    )


@require_POST
def save_dump(request):
    """A3: save the ticked rows of the brain dump list."""
    dump = BrainDumpFormSet(request.POST, prefix="dump")
    original = request.POST.get("original", "")
    if not dump.management_form.is_valid():
        messages.error(request, "Something went wrong. Please try Smart add again.")
        return redirect_home(request)

    # Only the ticked rows count; unticked rows may be left half-edited.
    chosen = [form for form in dump.forms if form["include"].value()]
    if not chosen:
        messages.error(request, "Nothing ticked. Tick the entries you want, or Discard.")
        return render_home(request, dump=dump, proposal_text=original)
    if not all(form.is_valid() for form in chosen):
        return render_home(request, dump=dump, proposal_text=original)

    for form in chosen:
        form.instance.owner = request.user
        form.save()
    messages.success(request, f"{len(chosen)} entries added." if len(chosen) > 1 else "Entry added.")
    return redirect_home(request)


@require_POST
def transcribe(request):
    """A2: turn a voice recording from the browser into text (JSON). Nothing is saved.

    The text goes into the add field; the user then presses Add or Smart add.
    """
    if not speech.is_available():
        return JsonResponse({"error": "Voice input is not installed."}, status=503)

    audio = request.FILES.get("audio")
    if audio is None or audio.size == 0:
        return JsonResponse({"error": "No recording received. Please try again."}, status=400)
    if audio.size > speech.MAX_AUDIO_BYTES:
        return JsonResponse({"error": "The recording is too long."}, status=400)

    try:
        text = speech.transcribe(audio)
    except speech.SpeechError as error:
        return JsonResponse({"error": str(error)}, status=422)
    return JsonResponse({"text": text})


@require_POST
def toggle_done(request, pk):
    """Mark an open todo as done, or a done todo as open again."""
    # Only looks in the user's own todos: notes and other people's todos give a 404.
    todo = get_object_or_404(request.user.entries.active(), pk=pk, kind=Entry.Kind.TODO)
    todo.done = not todo.done
    todo.save()
    return redirect_home(request)


def edit_entry(request, pk):
    """Show a todo or note in a form with its current values, and save the changes."""
    entry = get_object_or_404(request.user.entries.active(), pk=pk)
    form_class = TodoForm if entry.is_todo else NoteForm

    if request.method == "POST":
        form = form_class(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, "Entry saved.")
            return redirect_home(request)
    else:
        form = form_class(instance=entry)

    return render(
        request,
        "entries/edit.html",
        {"form": form, "entry": entry, "status": get_status(request)},
    )


def delete_entry(request, pk):
    """Ask for confirmation (GET), then move the entry to the trash (POST)."""
    entry = get_object_or_404(request.user.entries.active(), pk=pk)

    if request.method == "POST":
        entry.deleted_at = timezone.now()  # it stays in the database
        entry.save()
        messages.success(request, "Entry moved to the trash.")
        return redirect_home(request)

    return render(
        request,
        "entries/delete.html",
        {
            "question": f"Delete this {entry.kind}?",
            "name": entry.title,
            "warning": f"It stays in the trash for {get_settings(request.user).trash_days} days.",
            "cancel_url": get_home_url(request),
        },
    )


def trash(request):
    """Show the deleted entries, the last deleted one first."""
    trash_days = get_settings(request.user).trash_days
    request.user.entries.expired(trash_days).delete()

    entries = request.user.entries.in_trash()
    for entry in entries:
        entry.days_left = get_days_left(entry.deleted_at, trash_days)
    return render(
        request, "entries/trash.html", {"entries": entries, "trash_days": trash_days}
    )


@require_POST
def restore_entry(request, pk):
    """Take an entry out of the trash: it goes back to its own window."""
    entry = get_object_or_404(request.user.entries.in_trash(), pk=pk)
    entry.deleted_at = None
    entry.save()
    messages.success(request, "Entry restored.")
    return redirect("entries:trash")


def delete_forever(request, pk):
    """Ask for confirmation (GET), then really delete an entry in the trash (POST)."""
    entry = get_object_or_404(request.user.entries.in_trash(), pk=pk)

    if request.method == "POST":
        entry.delete()
        messages.success(request, "Entry deleted forever.")
        return redirect("entries:trash")

    return render(
        request,
        "entries/delete.html",
        {
            "question": f"Delete this {entry.kind} forever?",
            "name": entry.title,
            "warning": "This cannot be undone.",
            "cancel_url": reverse("entries:trash"),
        },
    )


def empty_trash(request):
    """Ask for confirmation (GET), then really delete everything in the trash (POST)."""
    entries = request.user.entries.in_trash()

    if request.method == "POST":
        entries.delete()
        messages.success(request, "The trash is empty.")
        return redirect("entries:trash")

    return render(
        request,
        "entries/delete.html",
        {
            "question": "Empty the trash?",
            "name": f"Entries in the trash: {entries.count()}",
            "warning": "They are deleted forever. This cannot be undone.",
            "cancel_url": reverse("entries:trash"),
        },
    )


def archive(request):
    """Show the todos that were done some days ago, the last done one first."""
    archive_days = get_settings(request.user).archive_days
    return render(
        request,
        "entries/archive.html",
        {"todos": request.user.entries.archived(archive_days), "archive_days": archive_days},
    )


def edit_settings(request):
    """Show the user's settings (GET) and save them (POST)."""
    form = SettingsForm(request.POST or None, instance=get_settings(request.user))
    if form.is_valid():
        form.save()
        messages.success(request, "Settings saved.")
        return redirect("entries:home")
    return render(request, "entries/settings.html", {"form": form})


def get_day_title(todo):
    """The heading above a todo in the calendar, e.g. "TODAY · Fri 4 Dec"."""
    if todo.is_overdue:
        return "OVERDUE"

    today = timezone.localdate()
    day = timezone.localdate(todo.due_at)
    title = dateformat.format(day, "D j M" if day.year == today.year else "D j M Y")
    if day == today:
        return f"TODAY · {title}"
    if day == today + timedelta(days=1):
        return f"TOMORROW · {title}"
    return title


def calendar(request):
    """Show the open todos that have a due date, the earliest first."""
    todos = request.user.entries.active().filter(
        kind=Entry.Kind.TODO, done=False, due_at__isnull=False
    )
    todos = todos.order_by("due_at")
    for todo in todos:
        todo.day_title = get_day_title(todo)  # the template groups by this title
    return render(request, "entries/calendar.html", {"todos": todos})
