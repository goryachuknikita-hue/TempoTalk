from unittest import mock
from django.db import IntegrityError
from django.test import Client, TestCase
import unittest
from django.urls import reverse
from unittest.mock import MagicMock, patch
from .views import *
from .models import *
from chatbot import views
from .utils import get_random_song, Spotify
from django.http import JsonResponse
import json
import random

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

@patch("chatbot.utils.Spotify", autospec=True)
class TestGetSpotifyLink(unittest.TestCase):
    #maxDiff = None

    def setUp(self):
        self.client = Client()
        

    def test_post_spotify_link (self, mock_spotify):
        mock_spotify.return_value.song_search.return_value = {
            'These Days - Nico': {
                'song_url': 'https://open.spotify.com/track/3uCkIqD0VzQUijbs8WIizs', 
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273b1235c0092f6658466e96819', 
                'duration': 210653 
            },
            'Alter Ego - Tame Impala': {
                'song_url': 'https://open.spotify.com/track/6SmV1Oo24nCZBPzIYkL4HZ', 
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273176e82d09ac75d62810f0056',
                'duration': 287906
            },
            'Breathe Me - Sia': {
                'song_url': 'https://open.spotify.com/track/37JmUbbwzKgfe30B8Sm670',
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273087c1aa3de723eb5d596d5e4', 
                'duration': 274933
            },
            'Smile at You - Fleetwood Mac': {
                'song_url': 'https://open.spotify.com/track/1oMHfIvmel8qvyshUWXaMT', 
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273018780ada265fb01b9cc89e5',
                'duration': 272373
            }
            
        }

        post_data = {'songs': ['These Days - Nico', 'Alter Ego - Tame Impala', 'Breathe Me - Sia', 'Smile at You - Fleetwood Mac']}
        response = self.client.post('/get_spotify_link/', json.dumps(post_data), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response, JsonResponse)
        self.assertEqual(response.json(), mock_spotify.return_value.song_search.return_value)

class TestChatView(unittest.TestCase):
    
    def setUp(self):
        self.client = Client()

    def test_chat_view(self):
        response = self.client.get(reverse('chat_view'))
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('moods', self.client.session)
        self.assertEqual(self.client.session['moods'], [])
        self.assertIn('username', self.client.session)
        self.assertTrue(self.client.session['username'].startswith('user_'))

class TestSongSelection(unittest.TestCase):
    def setUp(self):
        self.client = Client()
        self.mood_joy = Mood.objects.create(name="Joy")
        self.mood_sad = Mood.objects.create(name="Sadness")
        self.mood_anger = Mood.objects.create(name="Anger")
        self.song1 = Songs.objects.create(title="Test Song Joy", artist="Testing")
        self.song2 = Songs.objects.create(title="Song Test Joy", artist="Tested")
        self.song3 = Songs.objects.create(title="Test Sad Song", artist="Another Test")
        self.song4 = Songs.objects.create(title="Sad Song Test", artist="Tested")
        self.song5 = Songs.objects.create(title="Anger Test Song", artist="Tester")
        self.joy_song = MoodSong.objects.create(song=self.song1, mood=self.mood_joy)
        self.joy_song2 = MoodSong.objects.create(song=self.song2, mood=self.mood_joy)
        self.sad_song = MoodSong.objects.create(song=self.song3, mood=self.mood_sad)
        self.sad_song2 = MoodSong.objects.create(song=self.song4, mood=self.mood_sad)
        self.anger_song = MoodSong.objects.create(song=self.song5, mood=self.mood_anger)
    
    def test_available_songs_query(self):
        selected_songs = [self.song3]
        mood = Mood.objects.get(name__iexact="Sadness")

        available_songs = Songs.objects.filter(moodsong__mood=mood).exclude(id__in=[song.id for song in selected_songs])

        self.assertIn(self.song2, available_songs)
        self.assertNotIn(self.song3, available_songs)