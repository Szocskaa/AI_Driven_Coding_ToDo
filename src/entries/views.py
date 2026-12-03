from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import EntryForm
from .models import Entry

PROGRESS_BLOCKS = 20  # number of blocks in a full (100%) progress bar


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
    """Start page: progress bar, capture form, then all saved entries (newest first)."""
    if request.method == "POST":
        form = EntryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Entry added.")
            return redirect("entries:home")  # redirect so a reload doesn't add it twice
    else:
        form = EntryForm()

    return render(
        request,
        "entries/home.html",
        {"form": form, "entries": Entry.objects.all(), "progress": get_progress()},
    )


@require_POST
def toggle_done(request, pk):
    """Mark an open todo as done, or a done todo as open again."""
    todo = get_object_or_404(Entry, pk=pk, kind=Entry.Kind.TODO)  # notes can't be done
    todo.done = not todo.done
    todo.save()
    return redirect("entries:home")
