from django.db import IntegrityError
from django.test import Client, TestCase
import unittest
import random
from unittest.mock import MagicMock, patch
from .views import *
from .models import *
from .utils import get_random_song, Spotify

# https://stackoverflow.com/questions/28817342/django-unittest-with-mock
# https://stackoverflow.com/questions/21982136/how-can-i-set-session-data-from-inside-a-django-test
# https://www.youtube.com/watch?v=N_HLNV2UQjg

# Function to test the get_database_songs function in views.py
# This function returns the songs from the databse based on the moods gathered that are in the session
@patch("chatbot.views.get_random_song", autospec=True)
class TestGetDatabaseSongs(unittest.TestCase):

    def setUp(self):
        self.client = Client()
    
    def test_get_database_songs_all_moods(self, mock_get_random_song):
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}, {'id': '222222-2222-2222-2222222', 'mood': 'Joy'}, {'id': '3333333-33333-3333-3333333', 'mood': 'Anger'}, {'id': '4444444-4444-444-4444444', 'mood': 'Joy'}]
        session.save()
        mock_get_random_song.return_value = ['Clap Your Hands - Lady Gaga', 'The Glory - Kanye West', 'Madman - Silverchair', 'Songbird - Oasis']
        
        response = self.client.get('/get_database_songs/')

        self.assertTrue(mock_get_random_song.called)
        mock_get_random_song.assert_called_once_with(['Joy', 'Joy', 'Anger', 'Joy'])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(session['moods']), 4)
        self.assertEqual(len(response.json()), 4)
    
    def test_get_database_songs_with_3_moods(self, mock_get_random_song):
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}, {'id': '222222-2222-2222-2222222', 'mood': 'Joy'}, {'id': '3333333-33333-3333-3333333', 'mood': 'Anger'}]
        session.save()
        mock_get_random_song.side_effect = [
            ['Clap Your Hands - Lady Gaga', 'The Glory - Kanye West', 'Madman - Silverchair'],
            ['Songbird - Oasis'],
        ]
            
        response = self.client.get('/get_database_songs/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 4)
        self.assertEqual(mock_get_random_song.call_count, 2)
        mock_get_random_song.assert_called_with(['Joy'])

    def test_get_database_songs_with_2_moods(self, mock_get_random_song):
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}, {'id': '3333333-33333-3333-3333333', 'mood': 'Anger'}]
        session.save()
        mock_get_random_song.side_effect = [
            ['Clap Your Hands - Lady Gaga', 'Madman - Silverchair'],
            ['Songbird - Oasis'],
            ['The Glory - Kanye West'],
        ]

        response = self.client.get('/get_database_songs/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 4)
        mock_get_random_song.assert_called_with(['Joy'])

# Function to test the databse models that are a representation of our postgres database
class TestModels(unittest.TestCase):
    def test_model_songs(self):
        song = Songs.objects.create(title="Test Song", artist="Testing")

        self.assertEquals(str(song), 'Test Song by Testing')
        self.assertTrue(isinstance(song, Songs))

    def test_model_moodsong(self):
        s = Songs.objects.create(title="Test Song", artist="Testing")
        m = Mood.objects.create(name='Sadness')

        mood_song = MoodSong.objects.create(song=s, mood=m)
        self.assertTrue(isinstance(mood_song, MoodSong))
    
    def test_cascade_delete_song(self):
        s = Songs.objects.create(title="Test Song", artist="Testing")
        m = Mood.objects.create(name='Sadness')

        mood_song = MoodSong.objects.create(song=s, mood =m)
        s.delete()
        with self.assertRaises(MoodSong.DoesNotExist):
            MoodSong.objects.get(pk=mood_song.pk)

    def test_moodsong_without_song(self):
        m = Mood.objects.create(name='Sadness')

        with self.assertRaises(IntegrityError):
            MoodSong.objects.create(mood=m)