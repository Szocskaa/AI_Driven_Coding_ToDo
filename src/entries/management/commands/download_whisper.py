"""Download the Whisper speech model now, so the first voice input is fast.

Usage: python src/manage.py download_whisper
"""

from django.core.management.base import BaseCommand, CommandError

from ai import speech


class Command(BaseCommand):
    help = "Download the Whisper speech model used for voice input (A2)."

    def handle(self, *args, **options):
        if not speech.is_available():
            raise CommandError("faster-whisper is not installed: pip install -r requirements.txt")
        size = speech.model_size()
        self.stdout.write(f"Downloading Whisper model '{size}' (only needed once)...")
        speech._get_model()
        self.stdout.write(self.style.SUCCESS("Done. Voice input is ready and works offline."))
