from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import NoteForm, TodoForm
from .models import Entry

PROGRESS_BLOCKS = 20  # number of blocks in a full (100%) progress bar


def get_status(request):
    """Read the chosen filter from the URL, e.g. /?status=open. Default: all."""
    status = request.GET.get("status")
    return status if status in ("open", "done") else "all"


def redirect_home(request):
    """Go back to the start page and keep the chosen filter."""
    return redirect(f"{reverse('entries:home')}?status={get_status(request)}")


def get_progress():
    """Count the todos and work out how full the progress bar is."""
    todos = Entry.objects.filter(kind=Entry.Kind.TODO)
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


def home(request):
    """Start page: one window for the todos and one for the notes (newest first)."""
    # Both forms are on the same page; auto_id keeps their HTML ids different.
    todo_form = TodoForm(auto_id="todo_%s")
    note_form = NoteForm(auto_id="note_%s")

    if request.method == "POST":
        # The notes form sends a hidden field kind=note. Anything else is a todo.
        if request.POST.get("kind") == Entry.Kind.NOTE:
            form = note_form = NoteForm(request.POST, auto_id="note_%s")
        else:
            form = todo_form = TodoForm(request.POST, auto_id="todo_%s")

        if form.is_valid():
            form.save()
            messages.success(request, "Entry added.")
            return redirect_home(request)  # redirect so a reload doesn't add it twice

    todos = Entry.objects.filter(kind=Entry.Kind.TODO)
    status = get_status(request)
    if status != "all":
        todos = todos.filter(done=(status == "done"))

    return render(
        request,
        "entries/home.html",
        {
            "todo_form": todo_form,
            "note_form": note_form,
            "todos": todos,
            "status": status,
            "notes": Entry.objects.filter(kind=Entry.Kind.NOTE),
            "progress": get_progress(),
        },
    )


@require_POST
def toggle_done(request, pk):
    """Mark an open todo as done, or a done todo as open again."""
    todo = get_object_or_404(Entry, pk=pk, kind=Entry.Kind.TODO)  # notes can't be done
    todo.done = not todo.done
    todo.save()
    return redirect_home(request)


def edit_entry(request, pk):
    """Show a todo or note in a form with its current values, and save the changes."""
    entry = get_object_or_404(Entry, pk=pk)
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
    """Ask for confirmation (GET), then delete the entry (POST)."""
    entry = get_object_or_404(Entry, pk=pk)

    if request.method == "POST":
        entry.delete()
        messages.success(request, "Entry deleted.")
        return redirect_home(request)

    return render(
        request,
        "entries/delete.html",
        {"entry": entry, "status": get_status(request)},
    )
