from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from ai import llm

from .forms import NoteForm, ProposalForm, TodoForm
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


def render_home(request, todo_form=None, note_form=None, proposal=None, proposal_text=""):
    """Draw the start page. Forms with errors or an AI proposal can be passed in."""
    # Both forms are on the same page; auto_id keeps their HTML ids different.
    todo_form = todo_form or TodoForm(auto_id="todo_%s")
    note_form = note_form or NoteForm(auto_id="note_%s")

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
            "ai_available": llm.is_available(),
            "proposal": proposal,
            "proposal_text": proposal_text,
        },
    )


def home(request):
    """Start page: one window for the todos and one for the notes (newest first)."""
    if request.method == "POST":
        # The notes form sends a hidden field kind=note. Anything else is a todo.
        if request.POST.get("kind") == Entry.Kind.NOTE:
            form = NoteForm(request.POST, auto_id="note_%s")
            forms = {"note_form": form}
        else:
            form = TodoForm(request.POST, auto_id="todo_%s")
            forms = {"todo_form": form}

        if form.is_valid():
            form.save()
            messages.success(request, "Entry added.")
            return redirect_home(request)  # redirect so a reload doesn't add it twice
        return render_home(request, **forms)

    return render_home(request)


@require_POST
def smart_add(request):
    """A1: the AI turns free text into a proposal. Nothing is saved yet."""
    text = request.POST.get("title", "").strip()
    if not text:
        messages.error(request, "Type something first, then press Smart add.")
        return redirect_home(request)

    try:
        suggestion = llm.parse_quick_add(text, timezone.localtime().replace(tzinfo=None))
    except llm.AIError as error:
        messages.error(request, str(error))
        # Keep what the user typed so nothing is lost.
        todo_form = TodoForm(initial={"title": text}, auto_id="todo_%s")
        return render_home(request, todo_form=todo_form)

    proposal = ProposalForm(
        initial={
            "kind": suggestion.kind,
            "title": suggestion.title,
            "due_at": suggestion.due_at,
            "body": suggestion.body,
        },
        auto_id="ai_%s",
    )
    return render_home(request, proposal=proposal, proposal_text=text)


@require_POST
def save_proposal(request):
    """A1: save the AI proposal after the user checked (and maybe changed) it."""
    proposal = ProposalForm(request.POST, auto_id="ai_%s")
    if proposal.is_valid():
        proposal.save()
        messages.success(request, "Entry added.")
        return redirect_home(request)
    return render_home(
        request, proposal=proposal, proposal_text=request.POST.get("original", "")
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
