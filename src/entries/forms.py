from django import forms

from .models import Entry, UserSettings


class EntryForm(forms.ModelForm):
    """What todos and notes have in common. Use TodoForm or NoteForm."""

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Please type something to add.")
        return title


class TodoForm(EntryForm):
    due_at = forms.DateTimeField(
        required=False,
        label="Due",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
        ),
    )

    class Meta:
        model = Entry  # a new Entry is a todo by default
        fields = ["title", "body", "due_at"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "capture__field",
                    "placeholder": "C:\\> new todo",
                    "autofocus": True,
                }
            ),
            "body": forms.Textarea(attrs={"rows": 3, "placeholder": "Details (optional)"}),
        }
        labels = {"title": "New todo", "body": "Details"}
        error_messages = {"title": {"required": "Please type something to add."}}


class ProposalForm(EntryForm):
    """The AI's suggestion (A1), shown for the user to check, change and confirm."""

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
        fields = ["kind", "title", "due_at", "body"]
        widgets = {
            "kind": forms.Select,
            "body": forms.Textarea(attrs={"rows": 2, "placeholder": "Details (optional)"}),
        }
        labels = {"kind": "Type", "title": "Title", "body": "Details"}
        error_messages = {"title": {"required": "Please type something to add."}}

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("kind") == Entry.Kind.NOTE:
            cleaned["due_at"] = None  # notes have no due date
        return cleaned


class BrainDumpItemForm(ProposalForm):
    """One row of the A3 brain dump list: a proposal plus an 'include' tick box."""

    include = forms.BooleanField(required=False, initial=True, label="Add")

    class Meta(ProposalForm.Meta):
        fields = ["kind", "title", "due_at", "body"]
        widgets = {**ProposalForm.Meta.widgets, "body": forms.HiddenInput}


BrainDumpFormSet = forms.formset_factory(BrainDumpItemForm, extra=0)


class NoteForm(EntryForm):
    class Meta:
        model = Entry
        fields = ["title", "body"]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "capture__field", "placeholder": "new note…"}
            ),
            "body": forms.Textarea(attrs={"rows": 2, "placeholder": "text (optional)"}),
        }
        labels = {"title": "New note", "body": "Note text"}
        error_messages = {"title": {"required": "Please type something to add."}}

    def save(self, commit=True):
        self.instance.kind = Entry.Kind.NOTE
        return super().save(commit)


class SettingsForm(forms.ModelForm):
    class Meta:
        model = UserSettings
        fields = ["archive_days", "trash_days", "background"]
        widgets = {"background": forms.RadioSelect}
        labels = {
            "archive_days": "Archive done todos after",
            "trash_days": "Empty trash after",
        }
