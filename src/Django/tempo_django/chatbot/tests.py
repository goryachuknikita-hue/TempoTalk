from django.db import IntegrityError
from django.test import Client, TestCase
import unittest
from django.urls import reverse
from unittest.mock import Mock, patch
from .views import *
from .models import *
from .utils import get_random_song, Spotify
from django.http import JsonResponse
import json

# https://stackoverflow.com/questions/28817342/django-unittest-with-mock
# https://stackoverflow.com/questions/21982136/how-can-i-set-session-data-from-inside-a-django-test
# https://www.youtube.com/watch?v=N_HLNV2UQjg
# https://docs.python.org/3/library/unittest.mock.html#magicmock-and-magic-method-support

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

# This Tests the get_spofity function to make sure when 4 song names and artists are passed as strings,
# the correct items are returned from spotify. There will always be 4 songs passed to the function.            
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
                'song_url': 'https://open.spotify.com/track/2Bo0hh0yoQReC4reJav5DT',
                'image_url': 'https://i.scdn.co/image/ab67616d0000b2736d915e88ca70c17d80051772', 
                'duration': 272066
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

# This tests the rendering of the chatbot html page so that when it is reloaded or opened, the moods session list is set
# along with the unique user id for the session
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

# This tests the analyze_emotion function that categories the user's input into a mood. 
# Checks that moods are returned, the mood session list is updated and the 503 error is handled correctly
@patch("chatbot.views.requests.post", autospec=True)
class TestAnalyzeEmotion(unittest.TestCase):
    def setUp(self):
        self.client = Client()

    def test_valid_response_with_no_moods_in_session(self, mock_post):
        session = self.client.session
        session['moods'] = []
        session.save()
        
        mock_response = Mock(status_code=200)
        mock_response.json.return_value = [{'generated_text': 'Joy'}]
        mock_post.return_value = mock_response

        response = self.client.get('/analyze_emotion/', {'text': 'I am feeling great!'})
        response_data = json.loads(response.content)

        self.assertIn('moods', self.client.session)
        self.assertEqual(len(self.client.session['moods']), 1)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('id' in response_data['moods'][0])
        self.assertEqual(response_data['moods'][0]['mood'], 'Joy')

    def test_valid_response_with_moods_in_session(self, mock_post):
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}]
        session.save()

        mock_response = Mock(status_code=200)
        mock_response.json.return_value = [{'generated_text': 'Love'}]
        mock_post.return_value = mock_response

        response = self.client.get('/analyze_emotion/', {'text': 'I love going to the cinema'})
        response_data = json.loads(response.content)

        self.assertIn('moods', self.client.session)
        self.assertEqual(len(self.client.session['moods']), 2)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('id' in response_data['moods'][1])
        self.assertEqual(response_data['moods'][1]['mood'], 'Love')

    def test_model_loading_503(self, mock_post):
        session = self.client.session
        session['moods'] = []
        session.save()

        first_response = Mock(status_code=503)
        first_response.json.return_value = {'estimated_time': 5}

        second_response = Mock(status_code=200)
        second_response.json.return_value = [{'generated_text': 'Sadness'}]
        mock_post.side_effect = [first_response, second_response]

        response = self.client.get('/analyze_emotion/', {'text': 'I dont like it as much anymore'})
        response_data = json.loads(response.content)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_data['moods'][0]['mood'], 'Sadness')

# This function tests the get_random_song function in utils.py. Checks to see that songs are returned correctly to a corresponding mood.
# Makes sures that there is also no duplicate and that the filtering of the database is correct.
class TestGetRandomSong(unittest.TestCase):
    
    def test_songs_match_moods(self):
        song_selections = get_random_song(["Joy", "Sadness"])

        self.assertEqual(len(song_selections), 2)

        for selection in song_selections:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            songs_mood = Mood.objects.filter(moodsong__song=song)
            self.assertTrue(songs_mood.exists())
            self.assertTrue(songs_mood.filter(name__in=["Joy", "Sadness"]).exists())

    def test_duplicate_moods(self):
        song_selections = get_random_song(["Anger", "Anger"])

        self.assertEqual(len(song_selections), 2)
        self.assertEqual(len(set(song_selections)), 2)

        anger_mood = Mood.objects.get(name="Anger")

        for selection in song_selections:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            self.assertTrue(MoodSong.objects.filter(song=song, mood=anger_mood).exists())

    def test_exclusion_of_selected_songs(self):
        song_selections_joy = get_random_song(["Joy", "Joy"])
        song_selections_anger = get_random_song(["Anger"])

        joy_songs = set()
        for selection in song_selections_joy:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            joy_songs.add(song)

        anger_songs = set()
        for selection in song_selections_anger:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            anger_songs.add(song)

        self.assertTrue(joy_songs.isdisjoint(anger_songs))

@patch('requests.post', autospec=True)
class TestIntegrationTesting(unittest.TestCase):
    def setUp(self):
        self.client = Client()

    def test_chatbot_interaction(self, mock_post):
        session = self.client.session
        session['username'] = 'user_27362781'
        session.save()

        mock_post.return_value.json.return_value = {"responses": ["How has work been recently?"]}

        response = self.client.post('/chat/', {'message': 'My day has been good'}, content_type='application/json')

        self.assertIn('username', self.client.session)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertIn('How has work been recently?', response.json()['responses'])
    
    def test_conversation_start_via_trigger_function(self, mock_post):
        session = self.client.session
        session['username'] = 'user_27362781'
        session.save()

        mock_post.return_value.json.return_value = {"responses": ["How was your day today?"]}

        response = self.client.post('/trigger_rasa_rule/', {'intent': 'open'}, content_type='application/json')

        self.assertIn('username', self.client.session)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertIn('How was your day today?', response.json()['responses'])