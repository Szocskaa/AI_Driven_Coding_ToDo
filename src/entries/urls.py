from django.urls import path

from . import views

app_name = "entries"

urlpatterns = [
    path("", views.home, name="home"),
    path("entries/<int:pk>/toggle/", views.toggle_done, name="toggle_done"),
]
