from django.urls import path

from . import views

app_name = "entries"

urlpatterns = [
    path("", views.home, name="home"),
    path("entries/<int:pk>/toggle/", views.toggle_done, name="toggle_done"),
    path("smart-add/", views.smart_add, name="smart_add"),
    path("smart-add/save/", views.save_proposal, name="save_proposal"),
    path("smart-add/save-list/", views.save_dump, name="save_dump"),
    path("voice/", views.transcribe, name="transcribe"),
]
