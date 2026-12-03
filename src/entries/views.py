from django.shortcuts import render


def home(request):
    """Start page. S3 adds the entry form and the list here."""
    return render(request, "entries/home.html")
