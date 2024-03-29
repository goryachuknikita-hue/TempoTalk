from django.core.management.base import BaseCommand
from chatbot.models import *
import random

class Command(BaseCommand):
    help = 'Selects a random song based on a mood'

    def handle(self, *args, **options):
        mood_name = 'Joy'
        try:
            mood = Mood.objects.get(name=mood_name)
            songs = list(Songs.objects.filter(moodsong__mood=mood))
            if songs:
                song = random.choice(songs)
                self.stdout.write(self.style.SUCCESS(f'Selected Song: {song.title} by {song.artist}'))
            else:
                self.stdout.write(self.style.WARNING('No songs found for this mood'))
        except Mood.DoesNotExist:
            self.stdout.write(self.style.ERROR('Mood not found'))