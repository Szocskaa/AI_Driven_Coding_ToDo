from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

app_name = "entries"

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path(
        "login/",
        LoginView.as_view(template_name="entries/login.html", redirect_authenticated_user=True),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("entries/<int:pk>/edit/", views.edit_entry, name="edit_entry"),
    path("entries/<int:pk>/delete/", views.delete_entry, name="delete_entry"),
    path("entries/<int:pk>/toggle/", views.toggle_done, name="toggle_done"),
    path("smart-add/", views.smart_add, name="smart_add"),
    path("smart-add/save/", views.save_proposal, name="save_proposal"),
    path("smart-add/save-list/", views.save_dump, name="save_dump"),
    path("voice/", views.transcribe, name="transcribe"),
]
