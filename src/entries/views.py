from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import EntryForm
from .models import Entry


def home(request):
    """Start page: capture form on top, all saved entries below (newest first)."""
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
        {"form": form, "entries": Entry.objects.all()},
    )
