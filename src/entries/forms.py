from django import forms

from .models import Entry


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ["title"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "capture__field",
                    "placeholder": "Add a note or todo…",
                    "autofocus": True,
                }
            ),
        }
        labels = {"title": "New entry"}
        error_messages = {"title": {"required": "Please type something to add."}}

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Please type something to add.")
        return title
