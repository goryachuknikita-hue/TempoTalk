from django.core.management.base import BaseCommand
from chatbot.models import *
import random

# This was used as command - python manage.py select_random_song
# This was used to test the retrieval of songs based on a certain mood before implementing it properly.
# The link below helped us in writing the function
# https://simpleisbetterthancomplex.com/tutorial/2018/08/27/how-to-create-custom-django-management-commands.html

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