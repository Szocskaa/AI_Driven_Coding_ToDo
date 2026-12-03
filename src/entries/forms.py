from django import forms

from .models import Entry


class EntryForm(forms.ModelForm):
    due_at = forms.DateTimeField(
        required=False,
        label="Due",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
        ),
    )

    class Meta:
        model = Entry
        fields = ["kind", "title", "body", "due_at"]
        widgets = {
            "kind": forms.RadioSelect,
            "title": forms.TextInput(
                attrs={
                    "class": "capture__field",
                    "placeholder": "C:\\> new todo or note",
                    "autofocus": True,
                }
            ),
            "body": forms.Textarea(attrs={"rows": 3, "placeholder": "Details (optional)"}),
        }
        labels = {"kind": "Type", "title": "New entry", "body": "Details"}
        error_messages = {"title": {"required": "Please type something to add."}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Quick add with only a title still works: missing type = todo.
        self.fields["kind"].required = False
        self.fields["kind"].initial = Entry.Kind.TODO

    def clean_kind(self):
        return self.cleaned_data.get("kind") or Entry.Kind.TODO

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Please type something to add.")
        return title

    def clean(self):
        cleaned = super().clean()
        # Notes have no due date; drop one if the user filled it in anyway.
        if cleaned.get("kind") == Entry.Kind.NOTE:
            cleaned["due_at"] = None
        return cleaned
